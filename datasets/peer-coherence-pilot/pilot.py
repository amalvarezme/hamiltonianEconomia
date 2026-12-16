"""Offline peer-country experiment: python -B pilot.py {probe,run} NEW_DIRECTORY."""
import argparse
import csv
import hashlib
import json
import platform
from collections import defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

import controls
import networks
import panel

CFG = json.loads((panel.ROOT/'config.json').read_text())
ARMS = ('C0', 'C2', 'C3')


def save(path, rows):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def prediction(h, key, obs, values, model, arm, seed):
    c, t = key
    p, e, u = values
    if not np.isfinite(u):
        raise ValueError('Missing unemployment forecast')
    gap = None if p is None else abs(e-p*(1-u/100))
    if gap is not None and not np.isfinite(gap):
        raise ValueError('Nonfinite accounting gap')
    return dict(h=h, country=c, origin=panel.quarter(t-h), target=panel.quarter(t),
                model=model, arm=arm, seed=seed, p=obs[0], e=obs[1], u=obs[2],
                p_hat=p, e_hat=e, u_hat=u, gap=gap)


def forecast(data, h, seeds, epochs):
    train, val, test = panel.windows(data, h)
    inputs = (*panel.arrays(data, train, h), *panel.arrays(data, val, h))
    tx, ty, _ = panel.arrays(data, test, h)
    rows, histories, times = [], [], []
    start = perf_counter()
    for key, obs in zip(test, ty, strict=True):
        c, t = key
        history, starts = panel.history(data[c], t-h)
        for name, u in controls.predict(history, h, starts=starts).items():
            rows.append(prediction(h, key, obs, (None,None,u), 'control', name, None))
    times.append(dict(h=h, model='control', arm='B0-B4', seed=None, seconds=perf_counter()-start))
    for model, seed, arm in product(CFG['kinds'], seeds, ARMS):
        start = perf_counter()
        pred, epoch_log = networks.fit_predict(model, arm, seed, *inputs, tx, epochs, CFG['penalty'])
        meta = dict(h=h, model=model, arm=arm, seed=seed)
        times.append(dict(**meta, seconds=perf_counter()-start))
        histories.extend(dict(**meta, **record) for record in epoch_log)
        outputs = {arm:pred}
        if arm == 'C0':
            start = perf_counter()
            outputs['C1'] = networks.reconcile(pred)
            times.append(dict(h=h, model=model, arm='C1', seed=seed, seconds=perf_counter()-start))
        for label, values in outputs.items():
            for key, obs, result in zip(test, ty, values, strict=True):
                rows.append(prediction(h, key, obs, result, model, label, seed))
    return rows, histories, times


def compare(a, b, h):
    """Descriptive paired circular moving blocks; no independent seed or country draws."""
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError('Unpaired dates')
    n = len(a)
    block = CFG['block_quarters']
    rng = np.random.default_rng(CFG['bootstrap_seed'] + h)
    start = rng.integers(n, size=(CFG['resamples'], (n+block-1)//block, 1))
    take = ((start + np.arange(block)) % n).reshape(len(start), -1)[:, :n]
    delta = a - b
    est = delta[take].mean(axis=1)
    adjusted = delta - CFG['relative_margin'] * b
    return dict(dates=n, delta_mae_pp=delta.mean(), low95_pp=np.quantile(est,.025),
                high95_pp=np.quantile(est,.975), upper95_pp=np.quantile(est,.95),
                margin_adjusted_upper95_pp=np.quantile(adjusted[take].mean(axis=1),.95),
                inference='exploratory')


def metrics(items):
    ae = [abs(r['u_hat']-r['u']) for r in items]
    g = [r['gap'] for r in items if r['gap'] is not None]
    def mae(field):
        return np.mean([abs(r[field+'_hat']-r[field]) for r in items]) if g else None
    return dict(mae_u=np.mean(ae), rmse_u=np.sqrt(np.mean(np.square(ae))),
                mae_p=mae('p'), mae_e=mae('e'), mean_gap=np.mean(g) if g else None,
                incoherent_pct=100*np.mean(np.array(g)>CFG['incoherence_pp']) if g else None)


def score(rows, h):
    groups = defaultdict(list)
    for r in rows:
        key = r['arm'] if r['model']=='control' else r['model']+'_'+r['arm']
        groups[key].append(r)
    summary, country, pairs, losses = [], [], [], {}
    dates = sorted({r['target'] for r in rows})
    for name, items in groups.items():
        # Each arm has a rectangular grid, so the row mean weights each country equally.
        keys = {(r['country'],r['target'],r['seed']) for r in items}
        expected = set(product(panel.SURVEYS, dates, {r['seed'] for r in items}))
        if keys != expected or len(keys)!=len(items):
            raise ValueError('Incomplete or duplicated grid: '+name)
        summary.append(dict(h=h, method=name, dates=len(dates), **metrics(items)))
        for c in panel.SURVEYS:
            country.append(dict(h=h, country=c, method=name, **metrics([r for r in items if r['country']==c])))
        losses[name] = np.array([metrics([r for r in items if r['target']==t])['mae_u'] for t in dates])
    for kind in CFG['kinds']:
        for arm in ('C0','C1','C2','C3'):
            method = kind+'_'+arm
            for ref in ['B0','B1','B2','B3','B4',kind+'_C0',kind+'_C1']:
                if ref != method:
                    pairs.append(dict(h=h, method=method, reference=ref, **compare(losses[method],losses[ref],h)))
    return summary, country, pairs


def probe(data, out):
    train, val, _ = panel.windows(data, 1)
    inputs = (*panel.arrays(data, train, 1), *panel.arrays(data, val, 1))
    def once(kind, arm):
        networks.fit_predict(kind, arm, CFG['seeds'][0], *inputs, inputs[3][:8], 1, CFG['penalty'])
    once('GRU','C0')  # Load optimizer before measurement; no test inputs or labels.
    rows = []
    for kind, arm in product(CFG['kinds'], ARMS):
        start = perf_counter()
        once(kind, arm)
        rows.append(dict(arm=kind+'_'+arm, seconds_per_epoch=perf_counter()-start))
    scale = len(rows)*len(CFG['seeds'])*len(CFG['horizons'])*CFG['epochs']
    seconds = scale * np.mean([r['seconds_per_epoch'] for r in rows])
    timing = dict(device='cpu', threads=torch.get_num_threads(), measurements=rows,
                  total_updates=scale, estimated_seconds=seconds, range_seconds=[.8*seconds,1.2*seconds])
    (out/'timing.json').write_text(json.dumps(timing, indent=2)+'\n')
    print(timing)


def run(data, out):
    files = defaultdict(list)
    for h in CFG['horizons']:
        rows, epochs, timings = forecast(data, h, CFG['seeds'], CFG['epochs'])
        summary, countries, comparisons = score(rows,h)
        for name, records in [('forecasts',rows),('history',epochs),('runtime',timings),
                              ('scores',summary),('countries',countries),('paired',comparisons)]:
            files[name].extend(records)
        print(h, len(rows), 'predictions',len(epochs),'epochs',flush=True)
    for name, records in files.items():
        save(out/(name+'.csv'),records)
    sources = ['countries.csv','raw/manifest.json','config.json','panel.py','pilot.py','controls.py','networks.py']
    hashes = {name:hashlib.sha256((panel.ROOT/name).read_bytes()).hexdigest() for name in sources}
    result = dict(python=platform.python_version(), numpy=np.__version__, torch=torch.__version__,
                  device='cpu', threads=torch.get_num_threads(), source_sha256=hashes,
                  seconds=sum(r['seconds'] for r in files['runtime']))
    (out/'run.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['probe','run'])
    parser.add_argument('out',type=Path,help='fresh directory, never overwrite a release')
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.out.mkdir(parents=True,exist_ok=False)
    (probe if args.mode=='probe' else run)(panel.read(),args.out)
