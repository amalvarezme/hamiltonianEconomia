"""Build a separate source-coverage supplement to r08. No downloads, splices or fits."""
import csv
from collections import defaultdict
from decimal import Decimal
import json

import rebuild as base


OUT = base.OUT / 'expanded'
ILO = 'ilo-zenodo'
FX = 'fao-fx'
EDITION = '2026-11-20'
# Separate post-revision segments even if this redistribution omits a status.
BREAKS = {('ALB', '2023-Q1'): 'census_revision',
          ('BIH', '2021-Q1'): 'survey_redesign',
          ('MKD', '2023-Q1'): 'survey_redesign',
          ('MNE', '2021-Q1'): 'survey_redesign'}
DIAGNOSTIC = {
    ('CHL','M'): 'overlapping_survey_windows', ('CHL','Q'): 'prefer_INE_calendar_quarters',
    ('PER','M'): 'urban_national_mix_not_resolved',
    ('MNE','Q'): 'use_revised_MONSTAT_only', ('MNE','M'): 'sparse_periods',
    ('ALB','M'): 'sparse_periods', ('MKD','M'): 'sparse_periods',
}


def load(slug):
    root = base.DATA/('e0-'+slug)
    entries = json.loads((base.DATA/'registry.json').read_text())
    entry = next(e for e in entries if e['slug'] == root.name)
    source = json.loads((root/'source.json').read_text())
    qc = json.loads((root/'qc.json').read_text())
    if entry['license']['decision'] != 'allowed' or qc['status'] not in ('pass','warn'):
        raise ValueError(f'License or QC not cleared: {slug}')
    if qc['duplicates'] or qc['missing'] or qc['sha256'] != base.digest(root/'observations.csv'):
        raise ValueError(f'Invalid observations: {slug}')
    if source['extract_sha256'] != base.digest(root/'source-rows.csv'):
        raise ValueError(f'Source extract changed: {slug}')
    with (root/'source-rows.csv').open(encoding='utf-8-sig', newline='') as f:
        raw = list(csv.DictReader(f))
    return root, source, raw, base.read_rows(slug)


def supplement(inputs):
    root, source, raw, rows = load(ILO)
    if source['version'] != EDITION or source['doi'] != '10.5281/zenodo.24486853':
        raise ValueError('Reassess source continuity for another edition')
    lines = json.loads((root/'line-numbers.json').read_text())
    originals = dict(zip(lines, raw, strict=True))
    if len(originals) != len(rows) or len(rows) != len(lines):
        raise ValueError('Incomplete source line index')
    output = []
    for line, row in enumerate(rows, 2):
        iso, t, freq = row['iso'], row['period'], row['frequency']
        original = originals.pop(int(row['source_line']))
        if (original['geo'], original['period'], original['freq'], original['series_id'],
            original['value'], original['obs_status'] or 'not_recorded', original['licence']) != (
                iso, t, freq, 'ILO.UNEMP.RT.'+freq, row['value'], row['obs_status'], 'CC-BY-4.0'):
            raise ValueError(f'Untraceable observation {line}')
        if iso not in base.COUNTRIES or not 0 <= Decimal(row['value']) <= 100:
            raise ValueError(f'Unexpected row {line}')
        start, end = base.window(t)
        if start != row['period_start'] or base.period(base.index(t),freq) != t:
            raise ValueError(f'Invalid clock: {t}')
        extra = BREAKS.get((iso, t))
        if row['obs_status'] not in ('A','B','not_recorded'):
            raise ValueError('Review new observation flag')
        note = DIAGNOSTIC.get((iso,freq))
        output.append(dict(iso=iso,provider='sotw',series=f"sotw:{iso}:{row['indicator']}",
                           period=t, frequency=freq, reference_start=start, reference_end=end,
                           unemployment_pct=row['value'], scope='not_confirmed',
                           source_flag=row['obs_status'], flag='audit_break_'+extra if extra else row['obs_status'],
                           role='diagnostic' if note else 'review', restriction=note or 'verify_source_and_scope',
                           edition=EDITION,release_date=None,extract_line=line,source_line=row['source_line'],
                           **base.features(inputs,iso,t)))
    return output


def fx_checks(inputs):
    _, _, raw, rows = load(FX)
    seen, output = set(), []
    for row in rows:
        iso, t = row['iso'], row['period']
        source = raw[int(row['source_row'])-2]
        if (iso,t) in seen or (iso == 'MNE' and row['currency'] != 'EUR'):
            raise ValueError('Ambiguous currency or duplicate FX record')
        if (source['ISO Currency Code'], source['Year'], source['Flag'], Decimal(source['Value'])) != (
                row['currency'], t[:4], row['obs_status'], Decimal(row['value'])):
            raise ValueError('FX source mismatch')
        seen.add((iso,t))
        gem = inputs.get((iso,t),{}).get('gem_fx_lcu_usd')
        output.append(dict(iso=iso,period=t,currency=row['currency'],fao_lcu_usd=row['value'],
                           source_row=row['source_row'],flag=row['obs_status'],gem_lcu_usd=gem,
                           disposition='audit_only_monthly_statistic_unverified'))
    return output


def overlap(old, new):
    latest = {(r['iso'],r['period']): Decimal(r['unemployment_pct']) for r in new}
    groups = defaultdict(list)
    for r in old:
        if r['provider'] != 'ilo':
            continue
        other = latest.get((r['iso'],r['period']))
        if other is not None:
            groups[r['series']].append(abs(Decimal(r['unemployment_pct'])-other))
    return [dict(old_series=k, paired_periods=len(v), within_001_pp=sum(x<=Decimal('.001') for x in v),
                 mean_abs_diff_pp=round(sum(v)/len(v),6), max_abs_diff_pp=max(v)) for k,v in groups.items()]


def earlier_windows(panel):
    """Feasibility only: add earlier reference dates without altering the r08 cutoffs."""
    series = defaultdict(dict)
    for row in panel:
        if row['role'] in ('candidate', 'review'):
            series[row['series']][base.index(row['period'])] = row
    four = {'CHL','COL','MKD','PER'}
    out = []
    for name, countries in [('COL-M',{'COL'}), ('four-Q',four), ('six-Q',four|{'ALB','MEX'})]:
        freq = name[-1]
        scale = 12 if freq=='M' else 4
        for months in [6,9,12]:
            horizon = months*scale//12
            aligned = defaultdict(list)
            for key, rows in series.items():
                first = next(iter(rows.values()))
                if first['frequency'] != freq or first['iso'] not in countries:
                    continue
                breaks = {i:r['flag']=='B' or r['flag'].startswith('audit_break_')
                          for i,r in rows.items()}
                for origin in range(2014*scale,(base.STOP+1)*scale):
                    start = origin - 4*scale + 1
                    if not base.complete(breaks,start,origin+horizon):
                        continue
                    if not all(rows[j]['inflation_yoy_pct'] and rows[j]['gem_fx_lcu_usd']
                               for j in range(start,origin+1)):
                        continue
                    aligned[origin].append(dict(scenario=name,scenario_status='exploratory_only',
                        iso=first['iso'],series=key,months=months,history_start=rows[start]['period'],
                        origin=rows[origin]['period'],target_period=rows[origin+horizon]['period']))
            for _, group in sorted(aligned.items()):
                if {r['iso'] for r in group} == countries:
                    if len(group)!=len(countries):
                        raise ValueError('Multiple competing series, review before selecting')
                    out.extend(group)
    return out


def build():
    # Preserve the original candidate panel and its origin decisions, including edition boundaries.
    original, old_screen, old_origins, _, _ = base.build()
    _, inputs = base.read_inputs()
    added = supplement(inputs)
    by_series = defaultdict(list)
    for row in added:
        by_series[row['series']].append(row)
    screen, origins = [], []
    for key, series in sorted(by_series.items()):
        for summary, ids in base.screen_series(sorted(series,key=lambda r:r['period'])):
            screen.append(summary)
            origins.extend(ids)
    # Only add previously unsupported countries. Existing editions have precedence.
    prior = base.common_quarters(old_screen, old_origins)
    base_countries = {r['iso'] for r in prior}
    additions = [s for s in screen if s['iso'] not in base_countries]
    common = base.common_quarters(old_screen+additions, old_origins+origins)
    if not common or not base_countries.issubset({r['iso'] for r in common}):
        raise ValueError('Expansion would remove existing countries')
    selected = {r['series'] for r in common}
    earliest = min(base.index(r['history_start']) for r in common)
    last = max(base.index(r['target_period']) for r in common)
    # Include the full first calendar year when all history is available.
    start = earliest - earliest%4
    grid = []
    for r in original+added:
        if r['series'] not in selected or not start <= base.index(r['period']) <= last:
            continue
        grid.append({k:r[k] for k in ('iso','series','period','unemployment_pct','inflation_source',
                                      'inflation_yoy_pct','gem_fx_lcu_usd','edition','flag','role','extract_line')})
    keys = {(r['iso'],r['period']) for r in grid}
    if len(grid)!=len(keys) or len(keys)!=len(selected)*(last-start+1):
        raise ValueError('Incomplete aligned grid')
    if any(not r['inflation_yoy_pct'] or not r['gem_fx_lcu_usd'] for r in grid):
        raise ValueError('Missing core input in comparison grid')
    return dict(additional_series=added,new_support=screen,new_windows=origins,
                common_quarterly=common,quarterly_grid=sorted(grid,key=lambda r:(r['iso'],r['period'])),
                overlap=overlap(original,added),fx_checks=fx_checks(inputs),
                early_sensitivity=earlier_windows(original))


if __name__ == '__main__':
    tables = build()
    OUT.mkdir(exist_ok=True)
    info = dict(scope='Retrospective coverage only; no official enrollment or training',
                dated_origins=[], inputs={}, outputs={})
    for slug in (ILO,FX):
        info['inputs'][slug] = {f:base.digest(base.DATA/('e0-'+slug)/f)
                               for f in ('source.json','source-rows.csv','observations.csv')}
    info['inputs']['prior_manifest'] = base.digest(base.OUT/'manifest.json')
    for name, rows in tables.items():
        if not rows:
            raise ValueError('Review empty coverage output: '+name)
        path = OUT/(name+'.csv')
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        info['outputs'][path.name] = dict(rows=len(rows),sha256=base.digest(path))
    (OUT/'manifest.json').write_text(json.dumps(info, indent=2)+'\n')
    print({name:len(rows) for name,rows in tables.items()})
