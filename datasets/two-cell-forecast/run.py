"""Offline IA-HLN-C2 measurement study; refuse to overwrite a prior run."""
import argparse
import csv
from itertools import product

import numpy as np
import torch as t

from cell_design import PAIRS, NAMES
from forecast import (CFG, ROOT, acquire, batch, fit, old, panels, policies,
                      ranges, readout, reweight)


def label(k):
    return '+'.join(NAMES[i] for i in PAIRS[k])


def audit(p, w, fixed):
    f, m = p['f'], p['m']
    choices, diam = policies(m, w)
    chosen = choices['optimal']
    observed = acquire(m, w, chosen, lambda i, j: f[i, j])
    choices['validation_fixed'] = np.full(len(f), fixed)
    full = (w*p['centered'].numpy()).sum(1)
    # Post-hoc comparisons only, with the same W for every query policy.
    lo, hi = ranges(p, w)
    mid, span = (lo+hi)/2, hi-lo
    if not (np.all(lo <= full[:, None]+1e-8) and np.all(hi >= full[:, None]-1e-8)
            and np.all(span <= diam+1e-8)):
        raise AssertionError('Failed containment or pre-query bound')
    i = np.arange(len(f))
    np.testing.assert_allclose(observed, np.column_stack([lo[i, chosen], hi[i, chosen]]))
    choices['hindsight_fixed'] = np.full(len(f), diam.mean(0).argmin())
    choices['oracle_width'] = span.argmin(1)
    stats = {}
    for selector, k in choices.items():
        stats[selector] = (diam[i, k], span[i, k], mid[i, k], k)
    return stats, full, diam, span, mid


def score(test, val, w, wval, base, encoder, arm, seed, epoch, tables):
    _, vd = policies(val['m'], wval)
    stats, full, diam, span, mid = audit(test, w, vd.mean(0).argmin())
    y = test['y'][:, 2].numpy()
    info = dict(encoder=encoder, arm=arm, seed=seed, epoch=epoch)
    for selector, (d, s, estimate, k) in stats.items():
        tables['budget'].append(dict(**info, policy=selector, diameter=d.mean(), width=s.mean(),
            fidelity=abs(estimate-full).mean(), mae=abs(base+estimate-y).mean()))
    tables['budget'].append(dict(**info, policy='uniform', diameter=diam.mean(), width=span.mean(),
        fidelity=abs(mid-full[:, None]).mean(), mae=abs(base[:, None]+mid-y[:, None]).mean()))
    d, s, estimate, k = stats['optimal']
    for i, (c, q) in enumerate(test['keys']):
        tables['scores'].append(dict(**info, country=c, target=old.rates.panel.quarter(q),
            pair=label(k[i]), y=y[i], ols=float(test['anchor'][i]), base=base[i],
            full=base[i]+full[i], acquired=base[i]+estimate[i], diameter=d[i], width=s[i],
            lower=base[i]+estimate[i]-s[i]/2, upper=base[i]+estimate[i]+s[i]/2))


def colombia(tables):
    with (old.bounds.FLOW_PATH.parent/'colombia_historical.csv').open() as f:
        data = list(csv.DictReader(f))
    hist = batch([[float(row[k]) for k in NAMES] for row in data])
    stats, full, _, _, _ = audit(hist, reweight(hist['m']), PAIRS.index((1, 4)))
    for i, row in enumerate(data):
        for tag in ['optimal', 'to_U', 'row_or_column', 'importance']:
            d, s, est, k = stats[tag]
            tables['historical'].append(dict(group=row['stratum'], policy=tag, pair=label(k[i]),
                diameter=d[i], width=s[i], full_slope=full[i], midpoint=est[i]))
    country_rows = [(q0, q, np.array(r+c, float)/sum(r))
                    for country,q0,q,r,c in old.bounds.stock_steps(old.bounds.panel.release())
                    if country == "COL"]
    m = np.array([x[2] for x in country_rows])
    choices, d = policies(m, reweight(m))
    for i, (q0, q, _) in enumerate(country_rows):
        k = choices['optimal'][i]
        tables['scenarios'].append(dict(origin=q0, destination=q, pair=label(k),
            diameter=d[i,k], whole=d[i,choices['row_or_column'][i]], to_U=d[i,choices['to_U'][i]]))


def summarize(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault((row['encoder'], row['arm']), []).append(row)
    for (encoder, arm), group in grouped.items():
        def values(k):
            return np.array([r[k] for r in group]).reshape(-1, 20, 12)
        def losses(k):
            return abs(values(k)-values('y')).mean((0,1))
        def upper(k):
            return old.rates.pilot.compare(losses('acquired'), losses(k), 1)['upper95_pp']
        ref = upper('ols')
        yield dict(encoder=encoder, arm=arm, mae=losses('acquired').mean(),
            full_mae=losses('full').mean(), ols_mae=losses('ols').mean(),
            upper_vs_full=upper('full'), upper_vs_ols=ref, clears_ols=ref<CFG['margin_pp'],
            movement=abs(values('full')-values('base')).mean(),
            diam=values('diameter').mean(), width=values('width').mean(),
            fidelity=abs(values('full')-values('acquired')).mean())


def run(out):
    t.set_default_dtype(t.float64)
    t.set_num_threads(1)
    t.use_deterministic_algorithms(True)
    tr, val, test = panels()
    results = {name:[] for name in ['scores','budget','historical','scenarios']}
    if test['keys'] != sorted(test['keys']) or len(test['keys']) != 240:
        raise ValueError('Unexpected linked panel')
    score(test, val, reweight(test['m']), reweight(val['m']),
          test['b'][:, 2].numpy(), 'accounting', 'slope', 0, 0, results)
    for enc, arm, seed in product(CFG['families'], CFG['arms'], CFG['seeds']):
        model, epoch = fit(tr, val, enc, arm, seed)
        with t.no_grad():
            base, w = readout(model, test)
            _, wval = readout(model, val)
        score(test, val, w.numpy(), wval.numpy(), base.numpy(), enc, arm, seed, epoch, results)
        if seed == CFG['seeds'][-1]:
            print(enc, arm, flush=True)
    colombia(results)
    results['summary'] = list(summarize(results['scores']))
    out.mkdir()
    for name, rows in results.items():
        old.write(out/(name+'.csv'), rows)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=type(ROOT), help='new output directory')
    destination = cli.parse_args().output
    if destination.exists():
        cli.error('output already exists')
    run(destination)
