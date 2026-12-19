"""Enrollment check for experiments protocol v01 (price_check variant). Offline; no model fitting.

Reads the frozen panel, supplement and origin index, verifies the hashes the protocol locks, and
records one decision per track, country and named check. A failed check blocks its track until the
operator adjudicates it; this script never substitutes countries, series or editions.
"""
from collections import defaultdict
import csv
import json
import math

import audit_time
import rebuild as base

OUT = base.OUT/'temporal'/'enrollment'
VARIANT = 'price_check'
LOCKED = {'panel.csv': 'b1887bcbce0f800e22fa1118b0d1aa5e1d6f03c3265931c6965efbeaf3703889',
          'temporal/windows.csv': 'f7d58a05a8300dd405898fb8dac6b8818ad28456f70fcb79b57fdbebcb7b2c61'}
TRACKS = {
    'COL-M': dict(freq='M', origins=84, first='2014-01', last='2020-12', start='2010-02',
                  countries=('COL',), pre2020=False),
    'four-Q': dict(freq='Q', origins=17, first='2016-Q4', last='2020-Q4', start='2013-Q1',
                   countries=('CHL', 'COL', 'MKD', 'PER'), pre2020=False),
    'six-Q': dict(freq='Q', origins=9, first='2016-Q4', last='2018-Q4', start='2013-Q1',
                  countries=('ALB', 'CHL', 'COL', 'MEX', 'MKD', 'PER'), pre2020=True),
}
HORIZONS = (6, 9, 12)
CHECKS = ('locked_hashes', 'track_calendar', 'series_identifier', 'survey_window', 'age_sex_scope',
          'geographic_scope', 'adjustment_and_revision', 'cpi_definition', 'country_terms',
          'nonmissing_inputs', 'chile_target_nonoverlap', 'break_flags', 'target_period')
STATUSES = ('pass', 'fail', 'limitation', 'not_applicable')
# ILO OBSV_STATUS codes other than B (handled as a break) and R (real value).
BAD_STATUS = ('A', 'C', 'E', 'I', 'M', 'P', 'S', 'U')
NO_SPLICE = ('pre_revision_do_not_splice', 'urban_not_national')
ILO_RAW = base.DATA/'e0-ilo-archive'/'raw'
PERU_CPI_FIRST = '2013-Q1'
PERU_CPI_SERIES = 'PER.GA_2432.COI_COICOP_CP01T12.M'


def bad_status(codes):
    return [c for c in codes if c in BAD_STATUS]


def disjoint(windows):
    spans = sorted(windows)
    return all(a[1] < b[0] for a, b in zip(spans, spans[1:]))


def finite(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def raw_status(name, pick):
    """Period -> OBSV_STATUS for the single archived ILO series selected by pick(doc)."""
    docs = [d for d in json.loads((ILO_RAW/name).read_text())['series']['docs'] if pick(d)]
    if len(docs) != 1:
        raise ValueError(f'Expected one archived series in {name}, found {len(docs)}')
    doc = docs[0]
    codes = dict(doc.get('observations_attributes', [])).get('OBSV_STATUS', [''] * len(doc['period']))
    return doc['series_code'], dict(zip(doc['period'], codes))


def load_panel():
    rows = {}
    for name in ('panel.csv', 'expanded/additional_series.csv'):
        for r in audit_time.read_frozen(base.OUT/name):
            rows[r['series'], base.index(r['period'])] = r
    return rows


def frozen_keys():
    keys = []
    for w in audit_time.read_frozen(base.OUT/'temporal'/'windows.csv'):
        if w['variant'] != VARIANT or w['scenario'] not in TRACKS:
            continue
        freq = TRACKS[w['scenario']]['freq']
        months = int(w['months'])
        keys.append(dict(scenario=w['scenario'], variant=w['variant'], iso=w['iso'], series=w['series'],
                         origin=w['origin'], horizon_months=months,
                         horizon_periods=months if freq == 'M' else months//3,
                         start=w['start'], cutoff=w['cutoff'], target=w['target'],
                         price_column=w['price_column'], nonoverlap_subset=w['nonoverlap_subset'],
                         target_before_2020=w['target'] < '2020'))
    return keys


def run():
    checks = []

    def record(track, iso, check, status, evidence):
        checks.append(dict(track=track, iso=iso, check=check, status=status, evidence=evidence))

    hashes = {name: base.digest(base.OUT/name) for name in LOCKED}
    hash_ok = hashes == LOCKED
    rows, keys = load_panel(), frozen_keys()
    terms = base.verified_inputs()
    manifest_series = json.loads((base.OUT/'temporal'/'manifest.json').read_text())['series']

    for track, spec in TRACKS.items():
        freq, tk = spec['freq'], [k for k in keys if k['scenario'] == track]
        record(track, '*', 'locked_hashes', 'pass' if hash_ok else 'fail',
               '; '.join(f'{n} sha256 {h}' for n, h in hashes.items()))

        origins = sorted({k['origin'] for k in tk})
        cells = defaultdict(set)
        aligned = True
        for k in tk:
            cells[k['origin']].add((k['iso'], k['horizon_months']))
            step = k['horizon_months'] if freq == 'M' else k['horizon_months']//3
            aligned &= base.index(k['target']) == base.index(k['origin']) + step
        full = {(iso, h) for iso in spec['countries'] for h in HORIZONS}
        starts = {k['iso']: min(x['start'] for x in tk if x['iso'] == k['iso']) for k in tk}
        calendar_ok = (len(origins) == spec['origins'] and origins[:1] == [spec['first']]
                       and origins[-1:] == [spec['last']] and all(c == full for c in cells.values())
                       and aligned and set(starts.values()) == {spec['start']})
        record(track, '*', 'track_calendar', 'pass' if calendar_ok else 'fail',
               f'{len(origins)} common origins {origins[0] if origins else None}..'
               f'{origins[-1] if origins else None}; horizons {HORIZONS} months for every country; '
               f'first history start {sorted(set(starts.values()))}; protocol expects '
               f'{spec["origins"]} origins {spec["first"]}..{spec["last"]}, start {spec["start"]}')
        record(track, '*', 'target_period',
               ('pass' if all(k['target_before_2020'] for k in tk) else 'fail') if spec['pre2020']
               else 'not_applicable',
               f'latest target {max(k["target"] for k in tk)}; protocol requires all targets before 2020: '
               f'{spec["pre2020"]}')

        if 'CHL' not in spec['countries']:
            record(track, 'CHL', 'chile_target_nonoverlap', 'not_applicable', 'Chile is not in this track')

        for iso in spec['countries']:
            ck = [k for k in tk if k['iso'] == iso]
            series = {k['series'] for k in ck}
            sid = next(iter(series))
            span = sorted({t for k in ck for t in range(base.index(k['start']), base.index(k['target'])+1)})
            used = [rows.get((sid, t)) for t in span]
            present = [r for r in used if r is not None]
            ilo = sid.startswith('ilo:')

            ident_ok = (len(series) == 1 and manifest_series[track].get(iso) == sid
                        and len(present) == len(span) and {r['frequency'] for r in present} == {freq})
            record(track, iso, 'series_identifier', 'pass' if ident_ok else 'fail',
                   f'{sid}; temporal manifest {manifest_series[track].get(iso)}; '
                   f'{len(present)}/{len(span)} rows {base.period(span[0], freq)}..{base.period(span[-1], freq)} '
                   f'with frequency {sorted({r["frequency"] for r in present})}')

            mismatched = [r['period'] for r in present
                          if (r['reference_start'], r['reference_end']) != base.window(r['period'])]
            record(track, iso, 'survey_window', 'fail' if mismatched else 'pass',
                   f'reference window equals the calendar {"month" if freq == "M" else "quarter"} for '
                   f'{len(present) - len(mismatched)}/{len(present)} rows; mismatches {mismatched[:5]}')

            statuses = {}
            if ilo:
                code, statuses = raw_status('UNE_DEAP_SEX_AGE_RT.json',
                                            lambda d: d['series_code'] == sid.split(':', 2)[2])
                doc_age = 'AGE_10YRBANDS_TOTAL' in code and 'SEX_T' in code
                record(track, iso, 'age_sex_scope', 'pass' if doc_age else 'fail',
                       f'{code}: total age category, both sexes; no ages summed '
                       f'(e0-ilo-archive/README.md)')
            else:
                record(track, iso, 'age_sex_scope', 'limitation',
                       'INE ENE sheet AS, national, both sexes (e0-chl-ene/README.md); the age bound of '
                       'the labour force is not recorded in the extract')

            scopes = sorted({r['scope'] for r in present})
            if len(scopes) != 1 or scopes[0].startswith('urban'):
                scope_status = 'fail'
            elif scopes[0] == 'not_confirmed':
                scope_status = 'limitation'
            else:
                scope_status = 'pass'
            record(track, iso, 'geographic_scope', scope_status,
                   f'scope {scopes}; ILO scope is assigned only from explicit source qualifiers, so '
                   f'not_confirmed is not a national-coverage certification' if ilo else f'scope {scopes}')

            editions = sorted({r['edition'] for r in present})
            restrictions = sorted({r['restriction'] for r in present})
            used_status = [statuses.get(base.period(t, freq), '') for t in span] if ilo else []
            flagged = bad_status(used_status)
            if len(editions) != 1 or len(restrictions) != 1 or set(restrictions) & set(NO_SPLICE) or flagged:
                adj_status = 'fail'
            elif restrictions == ['scope_and_adjustment_check']:
                adj_status = 'limitation'
            else:
                adj_status = 'pass'
            record(track, iso, 'adjustment_and_revision', adj_status,
                   f'edition {editions}; restriction {restrictions}; archived OBSV_STATUS other than B/R in '
                   f'window: {sorted(set(flagged))}' if ilo else
                   f'edition {editions}; restriction {restrictions}; ordinary headline series, not the '
                   f'seasonally adjusted product (e0-chl-ene/README.md)')

            col = audit_time.price_column(iso, VARIANT)
            cols = {k['price_column'] for k in ck}
            sources = sorted({r['inflation_source'] for r in present})
            cpi_ok = cols == {col} and len(sources) == 1
            cpi_note = f'column {col}; windows use {sorted(cols)}; default inflation_source {sources}'
            if iso == 'PER':
                # Quarterly price inputs take the quarter-end month (rebuild.features).
                cpi_code, cpi = raw_status('CPI_NCYR_COI_RT.json',
                                           lambda d: d['series_code'] == PERU_CPI_SERIES)
                first = min(k['start'] for k in ck)
                months = [base.window(base.period(t, freq))[1][:7] for t in span]
                cpi_flags = bad_status([cpi.get(m, '') for m in months])
                cpi_breaks = [m for m in months if cpi.get(m, '') == 'B']
                cpi_ok &= (col == 'ilo_inflation_yoy_pct' and first >= PERU_CPI_FIRST and not cpi_flags
                           and not cpi_breaks)
                cpi_note += (f'; {cpi_code} year-on-year at quarter-end months from {first} (protocol: not '
                             f'before {PERU_CPI_FIRST}, not the metropolitan proxy); flagged '
                             f'{sorted(set(cpi_flags))}; breaks {cpi_breaks}')
            record(track, iso, 'cpi_definition', 'pass' if cpi_ok else 'fail', cpi_note)

            providers = {r['provider'] for r in present} | {'gem'}
            providers |= {'ilo' if col == 'ilo_inflation_yoy_pct' else
                          {'ine': 'ine_prices'}.get(s, s) for s in sources}
            missing_terms = sorted(providers - set(terms))
            record(track, iso, 'country_terms', 'fail' if missing_terms else 'pass',
                   '; '.join(f'{p}: {terms[p]["license"]} ({terms[p]["file"]}, qc {terms[p]["qc"]})'
                             for p in sorted(providers & set(terms))) +
                   (f'; not cleared: {missing_terms}' if missing_terms else ''))

            gaps = []
            for k in ck:
                lo, hi = base.index(k['start']), base.index(k['cutoff'])
                for t in range(lo, hi+1):
                    r = rows.get((sid, t))
                    if not r or not all(finite(r[c]) for c in ('unemployment_pct', col, 'gem_fx_lcu_usd')):
                        gaps.append((k['origin'], base.period(t, freq)))
                tr = rows.get((sid, base.index(k['target'])))
                if not tr or not finite(tr['unemployment_pct']):
                    gaps.append((k['origin'], k['target']))
            record(track, iso, 'nonmissing_inputs', 'fail' if gaps else 'pass',
                   f'unemployment, {col} and gem_fx_lcu_usd finite over every input history, target finite; '
                   f'{len(set(gaps))} gaps {sorted(set(gaps))[:5]}')

            if iso == 'CHL':
                targets = {k['target'] for k in ck}
                spans = [base.window(t) for t in sorted(targets)]
                stored = [(rows[sid, base.index(t)]['reference_start'], rows[sid, base.index(t)]['reference_end'])
                          for t in sorted(targets)]
                ok = disjoint(stored) and stored == spans
                record(track, iso, 'chile_target_nonoverlap', 'pass' if ok else 'fail',
                       f'{len(targets)} target quarters, reference windows pairwise disjoint calendar '
                       f'quarters: {ok}')

            breaks = {t: rows[sid, t]['flag'] == 'B' or rows[sid, t]['flag'].startswith('audit_break_')
                      or statuses.get(base.period(t, freq), '') == 'B'
                      for t in span if (sid, t) in rows}
            broken = [k['origin'] for k in ck
                      if not base.complete(breaks, base.index(k['start']), base.index(k['target']))]
            record(track, iso, 'break_flags', 'fail' if broken else 'pass',
                   f'no break flag (panel flag or archived OBSV_STATUS B) after a window start; '
                   f'{len(set(broken))} origins affected {sorted(set(broken))[:5]}')

    ledger = [dict(track=c['track'], iso=c['iso'], check=c['check'], action='block_track_until_adjudicated',
                   evidence=c['evidence']) for c in checks if c['status'] == 'fail']
    return checks, keys, ledger


def write(name, rows, fields):
    path = OUT/name
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return dict(rows=len(rows), sha256=base.digest(path))


def main():
    checks, keys, ledger = run()
    OUT.mkdir(exist_ok=True)
    outputs = {
        'checks.csv': write('checks.csv', checks, ['track', 'iso', 'check', 'status', 'evidence']),
        'keys.csv': write('keys.csv', keys, list(keys[0])),
        'exclusions.csv': write('exclusions.csv', ledger, ['track', 'iso', 'check', 'action', 'evidence']),
    }
    blocked = sorted({c['track'] for c in ledger})
    manifest = dict(protocol='experiments-retrospective-unemployment-forecasting-and-selective-shapley-v01',
                    variant=VARIANT, model_runs=0, blocked_tracks=blocked,
                    status_counts={s: sum(c['status'] == s for c in checks) for s in STATUSES},
                    inputs={n: base.digest(base.OUT/n) for n in ('panel.csv', 'expanded/additional_series.csv',
                                                                  'temporal/windows.csv', 'temporal/manifest.json')},
                    outputs=outputs)
    (OUT/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(dict(blocked_tracks=blocked, status_counts=manifest['status_counts'],
                          keys=len(keys)), indent=1))


if __name__ == '__main__':
    main()
