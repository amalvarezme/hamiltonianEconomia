"""Fit and stress release-aware IA-HLN from the frozen public Eurostat extract."""
import argparse
from collections import defaultdict
from copy import deepcopy
import csv
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch as t

import releases
from model_v3 import CFG, ROOT, Model, inputs, anchor, loss, examples, bank
import pilot_ia as previous


def groups(keys):
    index = defaultdict(list)
    for i, k in enumerate(keys):
        index[k].append(i)
    return index


def build(a, p, keys, masks, mode, beta=None, slack=1.):
    h, v, y = examples(a, p, keys)
    n = len(keys)
    z = np.zeros_like(v, dtype=bool)
    cycle = masks[np.arange(n) % len(masks)]
    if mode == 'mixed':
        hide = np.stack([z, cycle, ~z], axis=1)
    elif mode == 'partial':
        hide = np.broadcast_to(masks, (n, *masks.shape))
    else:
        hide = {'full': z, 'none': ~z, 'natural': z}[mode][:,None]
    idx = np.arange(n).repeat(hide.shape[1])
    shown = np.where(hide.reshape(-1,3,3), np.nan, v[idx])
    expanded = [keys[i] for i in idx]
    d = inputs(h[idx], shown, [k[1] for k in expanded], slack)
    if beta is not None:
        d['base'] = anchor(d, beta=beta)
    d.update(keys=expanded, y=y[idx], truth=t.tensor(v[idx]))
    return d


def blind(d):
    return {k:v for k,v in d.items() if k not in ('truth','y','keys','beta')}


def train(d, val, encoder, arm, seed, epochs=CFG['epochs']):
    t.manual_seed(seed)
    net = Model(encoder, arm)
    optimizer = t.optim.Adam(net.parameters(), lr=CFG['learning_rate'])
    best = float('inf')
    for epoch in range(1,epochs+1):
        net.train()
        optimizer.zero_grad()
        loss(net(blind(d)), d['y'], arm).backward()
        optimizer.step()
        net.eval()
        with t.no_grad():
            predicted = net(blind(val))['pred']
            score = (predicted[:,2]-val['y'][:,2]).abs().mean().item()
        if not np.isfinite(score):
            raise ValueError('Nonfinite validation score')
        if score < best:
            best, selected, state = score, epoch, deepcopy(net.state_dict())
    net.load_state_dict(state)
    return net, selected


@t.no_grad()
def evaluate(net,d):
    o = net(blind(d))
    p, e, u = o['pred'].unbind(1)
    if not t.isfinite(o['pred']).all() or (e-p*(1-u/100)).abs().max()>1e-10:
        raise ValueError('Invalid rate triplet')
    active, feasible = o['active'], o['feasible']
    truth = d['truth']
    rows = truth.sum(2)
    total = rows.sum(1)
    inside = ((rows>=d['lower']) & (rows<=d['upper'])).all(1)
    inside &= (total>=d['totals'][:,0]) & (total<=d['totals'][:,1])
    exact = (o['w']*(truth-d['previous'])).sum((1,2))
    covered = (o['lo']-1e-9<=exact) & (exact<=o['hi']+1e-9)
    if (active & inside & ~covered).any() or (inside & ~feasible).any():
        raise ValueError('Conditional bound failure')
    absent = truth.isnan().any((1,2))
    applied = o['effect'].abs()>1e-10
    wrong = t.sign(exact) != t.sign(o['effect'])
    if (applied & inside & wrong).any():
        raise ValueError('Sign error inside assumed support')
    def conditional(x):
        return t.where(active, x.double(), t.nan)
    fields = dict(forecast=u, actual=d['y'][:,2], participation=p, employment=e,
        ols=d['base'][:,2], seasonal=d['x'][:,0,2]*10+10,
        mae=(u-d['y'][:,2]).abs(), ref_mae=(d['base'][:,2]-d['y'][:,2]).abs(),
        fallback=~feasible, active=active, applied=applied,
        truth_shift=t.where(absent,t.nan,conditional(exact)),
        wrong_sign=t.where(applied & ~absent,wrong.double(),t.nan),
        inside=t.where(absent,t.nan,inside.double()),
        observed=conditional(o['observed']), inferred_lo=conditional(o['lo']-o['observed']),
        inferred_hi=conditional(o['hi']-o['observed']), width=conditional(o['hi']-o['lo']),
        shift=conditional(o['effect']), covered=t.where(absent,t.nan,conditional(covered)),
        missing=d['missing'])
    return {k:v.numpy() for k,v in fields.items()}


def assess(keys, errors, reference):
    """Average all repeated masks and seeds first; then pair dates as before."""
    by_date = groups([q for _, q in keys])
    arrays = [np.array([e[idx].mean() for q,idx in sorted(by_date.items())])
              for e in (errors,reference)]
    report = previous.rates.pilot.compare(*arrays,1)
    return report['delta_mae_pp'], report['upper95_pp']


def avg(x):
    return float(np.nanmean(x)) if np.isfinite(x).any() else None


def national():
    """Retain frozen observable-channel predictions without fabricating Eurostat links."""
    path = ROOT.parent/'ia-hln-pilot'/'Results'/'national'
    with (path/'controls.csv').open() as f:
        stats = {(r['country'],r['target']):r for r in csv.DictReader(f)}
    totals = defaultdict(list)
    with (path/'predictions.csv').open() as f:
        for r in csv.DictReader(f):
            if r['arm'] != 'ph' or r['encoder'] != 'gru':
                continue
            c, q = r['country'], r['target']
            ref = stats[c,q]
            y = float(ref['actual_u'])
            if float(r['actual_u']) != y or float(r['port_pp']) != 0.:
                raise ValueError('Inconsistent national evidence')
            totals[c].append([abs(float(x)-y) for x in (r['u'],ref['B2'],ref['B3'])])
    for c, vals in sorted(totals.items()):
        a,b,d = np.mean(vals,axis=0)
        yield dict(country=c, route='frozen_national_gru', prior_mae=a, b2=b, b3=d)


def record(name, d, models, root, summary, pairs):
    metrics = defaultdict(list)
    with gzip.GzipFile(filename=str(root/(name+'.csv.gz')), mode='xb', mtime=0) as stream:
        header = True
        for (enc,arm,seed), net in models.items():
            report = evaluate(net, d)
            metrics[enc,arm].append(report)
            if header:
                stream.write(('encoder,arm,seed,country,target,replica,'+','.join(report)+'\n').encode())
                header = False
            replicas = defaultdict(int)
            lines = []
            for i, (c,q) in enumerate(d['keys']):
                values = [float(z[i]) for z in report.values()]
                text = ','.join('' if np.isnan(x) else f'{x:.10g}' for x in values)
                lines.append(f'{enc},{arm},{seed},{c},{q//4}Q{q%4+1},{replicas[c,q]},{text}\n')
                replicas[c,q] += 1
            stream.write(''.join(lines).encode())
    for (enc,arm), reports in metrics.items():
        all_values = {k:np.concatenate([r[k] for r in reports]) for k in reports[0]}
        fields = {k:avg(all_values[k]) for k in ('mae','ref_mae','fallback','active','applied',
                                                'inside','width','covered','wrong_sign')}
        summary.append(dict(split=name, encoder=enc, arm=arm, cases=len(d['keys']),
                            seasonal_mae=avg(abs(all_values['seasonal']-all_values['actual'])), **fields))
        if name == 'test_partial' and arm == 'v3':
            for other in ['ols', *CFG['arms'][1:]]:
                ref = (all_values['ref_mae'] if other=='ols' else
                       np.concatenate([r['mae'] for r in metrics[enc,other]]))
                delta, upper = assess(d['keys']*len(reports),all_values['mae'],ref)
                pairs.append(dict(encoder=enc, ref=other, delta=delta, upper95=upper,
                                  below_margin=upper<CFG['mae_margin_pp']))


def run(out):
    t.set_num_threads(1)
    t.set_default_dtype(t.float64)
    t.use_deterministic_algorithms(True)
    a,p = releases.load()
    keys = releases.windows(a,p)
    masks = bank(p)
    d = build(a,p,keys['train'],masks,'mixed')
    d['base'] = anchor(d,d['y'])
    val = build(a,p,keys['val'],masks,'mixed',d['beta'])
    models, fits = {}, []
    for enc,arm,seed in product(CFG['encoders'], CFG['arms'], CFG['seeds']):
        net,epoch = train(d,val,enc,arm,seed)
        models[enc,arm,seed] = net
        fits.append(dict(encoder=enc,arm=arm,seed=seed,epoch=epoch))
        if seed == CFG['seeds'][-1]:
            print(enc,arm,flush=True)
    out.mkdir()
    summary, pairs = [], []
    for split in ('test','later','natural'):
        modes = ['natural'] if split=='natural' else ['partial','full','none']
        for mode in modes:
            case = split if split=='natural' else split+'_'+mode
            for factor in ([1.] if mode in ('full','none') else [1.,0.,2.]):
                sample = build(a,p,keys[split],masks,mode,d['beta'],factor)
                subset = models if factor==1 else {k:v for k,v in models.items() if k[1]=='v3'}
                tag = case+{1.:'',0.:'_exact',2.:'_wide'}[factor]
                record(tag, sample, subset, out, summary, pairs)
    for name, rows in [('fits',fits),('summary',summary),('comparisons',pairs),
                       ('national_reference',list(national()))]:
        previous.write(out/(name+'.csv'),rows)
    meta = dict(settings=CFG, python=sys.version.split()[0], numpy=np.__version__,
                torch=t.__version__, source_sha256=hashlib.sha256(releases.SOURCE.read_bytes()).hexdigest(),
                split_counts={k:len(v) for k,v in keys.items()}, mask_order=masks.astype(int).tolist(),
                beta=d['beta'].tolist())
    (out/'run.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path,help='new output directory, never overwrite an existing run')
    target = cli.parse_args().output
    if target.exists():
        cli.error('output already exists')
    run(target)
