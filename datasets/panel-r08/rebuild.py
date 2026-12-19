"""Build a retrospective evidence panel from frozen extracts only (no network)."""
import calendar
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path


OUT = Path(__file__).resolve().parent
DATA = OUT.parent
COUNTRIES = ('ALB', 'BIH', 'CHL', 'COL', 'MEX', 'MKD', 'MNE', 'PER', 'SRB')
SLUGS = dict(ilo='ilo-archive', gem='wb-gem', ine='chl-ene', monstat='mne-monstat',
             ine_prices='chl-cpi')
SURVEY_BREAKS = {('COL','BA_358','2022-Q1'): 'GEIH',
                 ('BIH','BA_493','2021-Q1'): 'BHAS',
                 ('MKD','BA_501','2023-Q1'): 'SSO'}
START, STOP = 2019, 2024


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(slug):
    with (DATA/f'e0-{slug}'/'observations.csv').open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def verified_inputs():
    registry = {x['slug']: x for x in json.loads((DATA/'registry.json').read_text())}
    info = {}
    for provider, slug in SLUGS.items():
        entry = registry['e0-'+slug]
        root = DATA/entry['slug']
        qc = json.loads((root/'qc.json').read_text())
        file = root/'observations.csv'
        if entry['license']['decision'] != 'allowed' or qc['status'] not in ('pass','warn'):
            raise ValueError(f'Not cleared: {slug}')
        if qc['sha256'] != digest(file) or qc['duplicates'] or qc['missing']:
            raise ValueError(f'Check the source extract again: {slug}')
        if provider == 'gem':
            log = json.loads((root/'requests.json').read_text())
        elif provider in ('ine','ine_prices'):
            log = [json.loads((root/'source.json').read_text())]
        else:
            log = json.loads((root/'sources.json').read_text())
            if provider == 'monstat':
                log = log['sources']
        for row in log:
            if digest(root/row['file']) != (row.get('sha256') or row['extract_sha256']):
                raise ValueError(f'Source evidence changed: {slug} {row["file"]}')
        info[provider] = dict(file=str(file.relative_to(DATA)), sha256=qc['sha256'],
                              license=entry['license']['host_license'], rows=qc['rows'],
                              source_url=entry['source']['url'], qc=qc['status'])
    return info


def month(y, m):
    return f'{y:04d}-{m:02d}'


def period(idx, freq):
    y, p = divmod(idx, 12 if freq == 'M' else 4)
    return month(y,p+1) if freq == 'M' else f'{y}-Q{p+1}'


def index(s):
    return int(s[:4])*(4 if '-Q' in s else 12)+int(s[6:] if '-Q' in s else s[5:])-1


def window(s):
    year = int(s[:4])
    if '-Q' in s:
        last = 3*int(s[6:])
        first = last-2
    else:
        first = last = int(s[5:])
    return month(year, first)+'-01', month(year,last)+f'-{calendar.monthrange(year,last)[1]}'


def complete(breaks, start, end):
    """A break starts a new segment, so it may only appear at the left edge."""
    return all(i in breaks and (i == start or not breaks[i]) for i in range(start, end+1))


def read_inputs():
    targets = []
    inputs = defaultdict(dict)
    def signal(iso, t, name, value):
        row = inputs[iso,t]
        if name in row or not Decimal(value).is_finite():
            raise ValueError((iso,t,name))
        row[name] = value

    def target(provider, iso, code, t, value, flag, scope, role, note, vintage, line):
        if iso not in COUNTRIES or not 0 <= Decimal(value) <= 100:
            raise ValueError((iso, t, value))
        start, end = window(t)
        targets.append(dict(iso=iso, provider=provider, series=f'{provider}:{iso}:{code}',
                            period=t, frequency='Q' if '-Q' in t else 'M', reference_start=start,
                            reference_end=end, unemployment_pct=value, scope=scope,
                            flag=flag, role=role, restriction=note, edition=vintage,
                            release_date=None, extract_line=line))

    for line,row in enumerate(read_rows('ilo-archive'),2):
        iso, t, code = row['iso'], row['period'], row['source_id']
        if row['indicator'] == 'CPI_NCYR_COI_RT':
            signal(iso,t,'ilo_inflation_yoy_pct',row['value'])
            continue
        if row['indicator'] != 'UNE_DEAP_SEX_AGE_RT':
            raise ValueError(row['indicator'])
        role, note = 'review', 'scope_and_adjustment_check'
        if iso == 'CHL':
            role, note = 'diagnostic', 'rolling_ENE_use_national_quarters'
        elif iso == 'MNE':
            role, note = 'diagnostic', 'pre_revision_do_not_splice'
        elif row['geographic_scope'] == 'urban':
            role, note = 'excluded', 'urban_not_national'
        elif iso == 'PER' and row['frequency'] == 'M':
            role, note = 'diagnostic', 'verify_reference_window'
        flag = row['obs_status']
        source_break = SURVEY_BREAKS.get((iso,code,t))
        if source_break:
            flag = 'audit_break_' + source_break
        target('ilo',iso,row['series_code'],t,row['value'],flag,row['geographic_scope'],
               role,note,row['indexed_at'][:10],line)

    for line,row in enumerate(read_rows('wb-gem'),2):
        iso, t, ind = row['iso'], row['period'].replace('M','-'), row['indicator']
        if row['frequency'] != 'M':
            raise ValueError('Recheck GEM frequency')
        if ind == 'UNEMPSA_':
            target('gem',iso,ind,t,row['value'],'not_provided','not_confirmed','diagnostic',
                   'original_frequency_scope_and_adjustment_uncertain','2026-12-09',line)
        else:
            name = {'CPTOTNSXN':'gem_cpi_index', 'DPANUSLCU':'gem_fx_lcu_usd',
                    'IPTOTNSKD':'gem_industry_constant_usd'}[ind]
            signal(iso,t,name,row['value'])

    for row in read_rows('chl-cpi'):
        signal('CHL',row['period'],'ine_inflation_yoy_pct',row['inflation_yoy_pct'])

    for line,row in enumerate(read_rows('chl-ene'),2):
        if row['is_calendar_quarter'] != '1':
            continue
        end = row['window_end']
        t = end[:4]+'-Q'+str(int(end[5:])//3)
        if (row['window_start'], end) != tuple(x[:7] for x in window(t)):
            raise ValueError('Misaligned ENE window')
        rate = 100*Decimal(row['unemployed_thousands'])/Decimal(row['labour_force_thousands'])
        if abs(rate-Decimal(row['unemployment_pct'])) > Decimal('1e-9'):
            raise ValueError('ENE denominator mismatch')
        target('ine','CHL','ENE-AS',t,row['unemployment_pct'],row['quality_status'],
               'national','candidate','revised_calendar_quarter','2026-11-27',line)

    for line,row in enumerate(read_rows('mne-monstat'),2):
        if row['indicator'] == 'cpi_yoy_pct':
            signal('MNE',row['period'].replace('M','-'),'monstat_inflation_yoy_pct',row['value'])
        elif row['indicator'] == 'unemployment_pct':
            t = row['period'].replace('Q','-Q')
            target('monstat','MNE','LFS-2026',t,row['value'],'B' if t=='2021-Q1' else 'revised',
                   'national_15_89','candidate','revised_2021_onward',row['source_document_date'],line)
        else:
            raise ValueError(row['indicator'])
    for (iso,t),row in inputs.items():
        prior = inputs.get((iso,period(index(t)-12,'M')),{}).get('gem_cpi_index')
        if prior and 'gem_cpi_index' in row:
            row['gem_inflation_yoy_pct'] = str(round(100*(Decimal(row['gem_cpi_index'])/Decimal(prior)-1),8))
    return sorted(targets,key=lambda r:(r['iso'],r['series'],r['period'])), inputs


def features(inputs, iso, t):
    end = index(window(t)[1][:7])
    prices = inputs.get((iso,period(end,'M')), {})
    count = 3 if '-Q' in t else 1
    fx = [inputs.get((iso,period(end-i,'M')),{}).get('gem_fx_lcu_usd') for i in range(count)]
    preferred = {'CHL':'ine', 'MNE':'monstat'}.get(iso, 'gem')
    return dict(inflation_source=preferred, inflation_yoy_pct=prices.get(preferred+'_inflation_yoy_pct'),
                gem_inflation_yoy_pct=prices.get('gem_inflation_yoy_pct'),
                ine_inflation_yoy_pct=prices.get('ine_inflation_yoy_pct'),
                gem_fx_lcu_usd=(fx[0] if count == 1 else
                                str(round(sum(map(Decimal,fx))/3,8)) if all(fx) else None),
                ilo_inflation_yoy_pct=prices.get('ilo_inflation_yoy_pct'),
                monstat_inflation_yoy_pct=prices.get('monstat_inflation_yoy_pct'))


def screen_series(rows):
    first = rows[0]
    freq, iso = first['frequency'], first['iso']
    stride, minimum, support = (12,48,24) if freq == 'M' else (4,16,8)
    by_time = {index(r['period']):r for r in rows}
    if len(by_time) != len(rows):
        raise ValueError(f"Duplicate target: {first['series']}")
    breaks = {i:r['flag']=='B' or r['flag'].startswith('audit_break_') for i,r in by_time.items()}
    full = {i for i,r in by_time.items() if r['inflation_yoy_pct'] and r['gem_fx_lcu_usd']}
    for h in ((6,9,12) if freq=='M' else (2,3,4)):
        ids = []
        for i in range(START*stride, (STOP+1)*stride):
            left = i-minimum+1
            if not complete(breaks,left,i+h):
                continue
            # Only the input history through the origin is visible to a future estimator.
            core = all(j in full for j in range(left,i+1))
            ids.append(dict(iso=iso,provider=first['provider'],series=first['series'],
                            frequency=freq,horizon=h,origin=period(i,freq),history_start=period(left,freq),
                            reference_cutoff=by_time[i]['reference_end'],target_period=period(i+h,freq),
                            target_start=by_time[i+h]['reference_start'],
                            target_end=by_time[i+h]['reference_end'],core_complete=core,
                            role=first['role'],track='retrospective_screen_only'))
        count = sum(x['core_complete'] for x in ids)
        allowed = first['role'] in ('candidate','review')
        summary = dict(iso=iso,provider=first['provider'],series=first['series'],frequency=freq,
                       first=first['period'],last=rows[-1]['period'],n=len(rows),breaks=sum(breaks.values()),
                       horizon=h,required_history=minimum,required_origins=support,
                       target_windows=len(ids),core_windows=count,role=first['role'],
                       supported=allowed and count>=support,
                       reason=first['restriction'],dated_eligible=False)
        yield summary, ids if allowed else []


def build():
    manifest = dict(inputs=verified_inputs(), dated_origins=[], model_runs=0,
                    scope='Reference-period feasibility only; no historical first releases inferred')
    panel, inputs = read_inputs()
    groups = defaultdict(list)
    for row in panel:
        row.update(features(inputs,row['iso'],row['period']))
        groups[row['series']].append(row)
    screen, origins = [], []
    for group in groups.values():
        for summary, ids in screen_series(group):
            screen.append(summary)
            origins.extend(ids)
    fields = ('gem_cpi_index', 'gem_inflation_yoy_pct', 'gem_fx_lcu_usd', 'ine_inflation_yoy_pct',
              'ilo_inflation_yoy_pct', 'monstat_inflation_yoy_pct', 'gem_industry_constant_usd')
    signals = [dict(iso=iso, period=t, **{k: values.get(k) for k in fields})
               for (iso,t), values in sorted(inputs.items())]
    return panel, screen, origins, signals, manifest


def common_quarters(screen, origins):
    """Intersect retrospective dates per horizon; do not drop a country to enlarge the sample."""
    passing = defaultdict(set)
    countries = {}
    for row in screen:
        if row['frequency'] == 'Q' and row['supported']:
            passing[row['series']].add(row['horizon'])
            countries[row['series']] = row['iso']
    selected = {s for s, horizons in passing.items() if horizons == {2,3,4}}
    if len({countries[s] for s in selected}) != len(selected):
        raise ValueError('Multiple supported series for one country: prespecify a source')
    grouped = defaultdict(list)
    for row in origins:
        if row['series'] in selected and row['core_complete']:
            grouped[row['origin'],row['horizon']].append(row)
    return [r for _,rows in sorted(grouped.items())
            if len(rows)==len(selected) and {x['series'] for x in rows}==selected
            for r in rows]


def write_table(name, rows):
    path = OUT/name
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return dict(rows=len(rows), sha256=digest(path))


if __name__ == '__main__':
    panel, screen, origins, signals, manifest = build()
    common = common_quarters(screen,origins)
    if not common:
        raise ValueError('No common quarterly sample: review support before writing')
    manifest['outputs'] = {name: write_table(name,rows) for name, rows in
                           [('panel.csv',panel),('support.csv',screen),('origins.csv',origins),
                            ('signals.csv',signals),('common_quarterly.csv',common)]}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print({name:v['rows'] for name,v in manifest['outputs'].items()})
