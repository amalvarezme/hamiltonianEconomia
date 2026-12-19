"""Offline r08 temporal feasibility audit. No forecasting, series splices or split registration."""
from collections import defaultdict
import csv
import json

import rebuild as base

OUT = base.OUT/'temporal'
COUNT_KEYS = ('origins_h6', 'origins_h9', 'origins_h12')
VARIANTS = {'original': 0, 'price_check': 0, 'lag1': 1, 'lag2': 2, 'pre2020': 0}


def read_frozen(path):
    manifest = json.loads((path.parent/'manifest.json').read_text())
    if base.digest(path) != manifest['outputs'][path.name]['sha256']:
        raise ValueError(f'Changed snapshot: {path.name}')
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def spaced(origins, width):
    """Greedy maximum cardinality of disjoint equal-length forecast intervals."""
    chosen = []
    for t in sorted(set(origins)):
        if not chosen or t-chosen[-1] >= width:
            chosen.append(t)
    return chosen


def price_column(iso, variant):
    return 'ilo_inflation_yoy_pct' if iso=='PER' and variant!='original' else 'inflation_yoy_pct'


def candidate_dates():
    # Start from the exact candidate sets, never manufacture origins by relaxing a screen.
    root = base.OUT/'expanded'
    records = read_frozen(root/'early_sensitivity.csv')
    for row in read_frozen(root/'common_quarterly.csv'):
        records.append(dict(scenario='five-Q', iso=row['iso'], series=row['series'],
                            origin=row['origin'], months=3*int(row['horizon']),
                            target_period=row['target_period']))
    scenarios = defaultdict(dict)
    dates = defaultdict(lambda: defaultdict(set))
    for r in records:
        name, iso, t, h = r['scenario'], r['iso'], base.index(r['origin']), int(r['months'])
        if base.index(r['target_period']) != t + (h if name.endswith('-M') else h//3):
            raise ValueError('Horizon misalignment')
        if scenarios[name].setdefault(iso,r['series']) != r['series']:
            raise ValueError('Source splice')
        group = dates[name][t,h]
        if iso in group:
            raise ValueError('Duplicate origin')
        group.add(iso)
    for name, groups in dates.items():
        if not all(group == set(scenarios[name]) for group in groups.values()):
            raise ValueError('Unmatched countries')
    return scenarios, dates


def analyze():
    panel = defaultdict(dict)
    breaks = defaultdict(dict)
    for file in (base.OUT/'panel.csv', base.OUT/'expanded/additional_series.csv'):
        for r in read_frozen(file):
            key, t = r['series'], base.index(r['period'])
            if t in panel[key]:
                raise ValueError('Duplicate target')
            panel[key][t] = r
            breaks[key][t] = r['flag']=='B' or r['flag'].startswith('audit_break_')
    scenarios, dates = candidate_dates()
    windows, summary = [], {}
    for name, countries in scenarios.items():
        freq = name[-1]
        scale = 12 if freq=='M' else 4
        for variant, lag in VARIANTS.items():
            accepted = {6: set(), 9: set(), 12: set()}
            for t,h in dates[name]:
                target = t + h*scale//12
                cutoff = t-lag
                start = cutoff - 4*scale + 1
                if variant=='pre2020' and target >= 2020*scale:
                    continue
                if 'PER' in countries and variant!='original' and start < 2013*scale:
                    continue
                for iso, series in countries.items():
                    if not base.complete(breaks[series], start, target):
                        break
                    col = price_column(iso,variant)
                    if not all(panel[series][k][col] and panel[series][k]['gem_fx_lcu_usd']
                               for k in range(start,cutoff+1)):
                        break
                else:
                    accepted[h].add(t)
            if variant=='original' and sum(map(len,accepted.values())) != len(dates[name]):
                raise ValueError(f'Failed to reproduce {name}')
            shared = sorted(set.intersection(*accepted.values()))
            sparse = spaced(shared, scale+lag)
            summary[name,variant] = dict(scenario=name, variant=variant, countries=len(countries),
                **{key:len(accepted[h]) for key,h in zip(COUNT_KEYS,(6,9,12))},
                common=len(shared), first=base.period(shared[0],freq) if shared else None,
                last=base.period(shared[-1],freq) if shared else None, spaced=len(sparse),
                horizon_width=scale+lag, lag_periods=lag, frequency=freq)
            for t in shared:
                cutoff = t-lag
                start = cutoff - 4*scale + 1
                for iso,series in sorted(countries.items()):
                    for h in accepted:
                        windows.append(dict(scenario=name, variant=variant, iso=iso, series=series,
                            months=h, start=base.period(start,freq), cutoff=base.period(cutoff,freq),
                            origin=base.period(t,freq),target=base.period(t+h*scale//12,freq),
                            price_column=price_column(iso,variant),nonoverlap_subset=t in sparse,
                            status='retrospective_audit_only'))
    return scenarios, windows, summary


def main():
    scenarios, windows, summary = analyze()
    OUT.mkdir(exist_ok=True)
    manifest = dict(series=scenarios, dated_origins=[], model_runs=0, inputs={}, outputs={})
    for source in ('panel.csv','expanded/early_sensitivity.csv','expanded/common_quarterly.csv',
                   'expanded/additional_series.csv'):
        manifest['inputs'][source] = base.digest(base.OUT/source)
    for filename,rows in [('summary.csv',list(summary.values())),('windows.csv',windows)]:
        path = OUT/filename
        with path.open('w',encoding='utf-8',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        manifest['outputs'][filename] = dict(rows=len(rows),sha256=base.digest(path))
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__ == '__main__':
    main()
