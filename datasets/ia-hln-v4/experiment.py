"""Offline v4 fits and nested-disclosure checks. Output must be a fresh folder."""
import argparse
import csv
import gzip
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch as t

import check_release as audit
from joint import CFG, TOL, fit, decision, data, calibrate, v3, releases
from study_v3 import build, assess


def prepare():
    a,p = releases.load()
    windows = releases.windows(a,p)
    band = calibrate(a)
    sample = build(a,p,windows['train'],v3.bank(p),'mixed')
    v3.anchor(sample,sample['y'])
    beta = sample['beta']
    modes = dict(train='fit',val='fit',test='partial',later='partial',natural='natural')
    parts = {k:data(a,p,windows[k],mode,band,beta) for k,mode in modes.items()}
    for k in ('test','later'):
        parts[k+'_full'] = data(a,p,windows[k],'full',band,beta)
    return parts,band,beta


def refine_batch(d):
    result = audit.refinements(d)
    idx = result['idx']
    return dict(x=d['x'],country=d['country'],index=d['index'][idx],old=idx,
                lo=t.tensor(result['lo']),hi=t.tensor(result['hi']),
                incompatible=result['incompatible'])


@t.no_grad()
def verify(net,d,refined):
    lo,hi = net(d)
    new_lo,new_hi = net(refined)
    ix = refined['old']
    return int(((new_lo < lo[ix]-TOL)|(new_hi > hi[ix]+TOL)).sum())


def reversals(delta, truth):
    issued = delta.abs()>TOL
    return (issued & (truth.abs()>TOL) & (delta*truth<0),
            issued & (truth.abs()<=TOL))


@t.no_grad()
def evaluate(net,d):
    lo,hi = net(d)
    end1,end2 = net(d,d['lo']),net(d,d['hi'])
    delta = decision(d,lo,hi)
    # Reveal the measured bottleneck only after selecting the correction.
    baseline = d['base']
    forecast = v3.decode(baseline, delta, 'exact')
    true_effect = net(d,d['truth'])
    issued = delta.abs()>TOL
    flip, erased = reversals(delta,true_effect)
    if (d['inside'] & ((true_effect<lo-TOL)|(true_effect>hi+TOL)|flip|erased)).any():
        raise AssertionError('Admissible disclosure broke the score certificate')
    if not t.isfinite(forecast).all() or (forecast[:,1]-forecast[:,0]*(1-forecast[:,2]/100)).abs().max()>TOL:
        raise AssertionError('Invalid decoded rates')
    interior = (lo<t.minimum(end1,end2)-TOL)|(hi>t.maximum(end1,end2)+TOL)
    wrong_endpoint = ((t.minimum(end1,end2)>TOL)&(lo<=TOL))|((t.maximum(end1,end2)<-TOL)&(hi>=-TOL))
    err = baseline[:,2]-d['y'][:,2]
    def shown(x):
        return t.where(d['valid'],x,t.nan)
    fields = dict(ols=baseline[:,2], forecast=forecast[:,2], actual=d['y'][:,2],
                  mae=abs(forecast[:,2]-d['y'][:,2]), ref_mae=abs(err), change=delta,
                  issued=issued, flip=flip, measured_effect=true_effect, k=d['truth'],
                  k_lo=shown(d['lo']), k_hi=shown(d['hi']), effect_lo=shown(lo), effect_hi=shown(hi),
                  valid=d['valid'], inside=t.where(d['known'],d['inside'].double(),t.nan),
                  missed_extreme=interior, false_endpoint_sign=wrong_endpoint)
    strict_cycle = (d['lo']>TOL)|(d['hi']<-TOL)
    fields.update(erased=erased, strict_interior=interior & strict_cycle,
                  strict_false=wrong_endpoint & strict_cycle)
    return {k:v.numpy() for k,v in fields.items()}


def aggregate(name,d,networks,out,results,pairs):
    by_arm = {}
    with gzip.GzipFile(filename=str(out/(name+'.csv.gz')),mode='xb',mtime=0) as f:
        for i,((encoder,arm,seed),net) in enumerate(networks.items()):
            values = evaluate(net,d)
            by_arm.setdefault((encoder,arm),[]).append(values)
            if not i:
                f.write(('encoder,arm,seed,country,target,mask,'+','.join(values)+'\n').encode())
            for index,((country,q),row) in enumerate(zip(d['keys'],zip(*values.values()),strict=True)):
                replica = index%28+1 if name in ('test','later') else 0
                string = ','.join('' if np.isnan(x) else f'{float(x):.12g}' for x in row)
                f.write(f'{encoder},{arm},{seed},{country},{q//4}Q{q%4+1},{replica},{string}\n'.encode())
    for (enc,arm),stats in by_arm.items():
        x = {k:np.concatenate([row[k] for row in stats]) for k in stats[0]}
        known = np.isfinite(x['k'])
        issued = x['issued']
        results.append(dict(split=name,encoder=enc,arm=arm,replicas=len(issued),
            mae=x['mae'].mean(),ols=x['ref_mae'].mean(),issued=issued.sum(),
            flips=int(x['flip'].sum()) if known.any() else None,
            erased=int(x['erased'].sum()) if known.any() else None,
            inside_retractions=int((x['flip']|x['erased'])[x['inside']==1].sum()) if known.any() else None,
            strict_interior=x['strict_interior'].sum(),strict_false=x['strict_false'].sum(),
            movement=abs(x['change']).mean(), interior=x['missed_extreme'].sum(),
            endpoint_false=x['false_endpoint_sign'].sum()))
        if name=='test' and arm=='joint':
            for other in ['ols',*CFG['arms'][1:]]:
                ref = x['ref_mae'] if other=='ols' else np.concatenate(
                    [r['mae'] for r in by_arm[enc,other]])
                delta,upper = assess(d['keys']*len(stats),x['mae'],ref)
                pairs.append(dict(encoder=enc,comparator=other,delta=delta,upper95=upper,
                                  below_margin=upper<CFG['delta']))


def run(out):
    t.set_num_threads(1)
    t.use_deterministic_algorithms(True)
    t.set_default_dtype(t.float64)
    parts,band,beta = prepare()
    models, fits = {}, []
    for enc,arm,seed in product(CFG['families'],CFG['arms'],CFG['seeds']):
        net,epoch = fit(parts['train'],parts['val'],enc,arm,seed)
        models[enc,arm,seed] = net
        fits.append(dict(encoder=enc,arm=arm,seed=seed,epoch=epoch))
        if seed==CFG['seeds'][-1]:
            print(enc,arm,flush=True)
    out.mkdir()
    results, pairs, checks, cycles, prior = [],[],[],[],[]
    for split in ('test','later','natural','test_full','later_full'):
        d = parts[split]
        cycles.extend(audit.audit_cycles(d,split))
        aggregate(split,d,models,out,results,pairs)
        if split not in ('test','later'):
            continue
        prior.extend(audit.earlier(split))
        sub = refine_batch(d)
        full = parts[split+'_full']
        for key,net in models.items():
            violations = verify(net,d,sub)
            with t.no_grad():
                measured = net(d,d['truth'])
                complete = net(full,full['truth']).repeat_interleave(28)
                error = (measured-complete).abs().max().item()
            if violations or error>TOL:
                raise AssertionError('Re-encoding broke the common structural mapping')
            checks.append(dict(split=split,encoder=key[0],arm=key[1],seed=key[2],
                admissible=len(sub['index']),excluded=sub['incompatible'],violations=violations,
                reencoding_error=error))
    for name,rows in [('summary',results),('comparisons',pairs),('fits',fits),
                      ('nested',checks),('cycles',cycles),('v3',prior),('colombia',list(audit.colombia()))]:
        audit.old.write(out/(name+'.csv'),rows)
    meta = dict(settings=CFG,python=sys.version.split()[0],numpy=np.__version__,torch=t.__version__,
                calibration=band.tolist(),beta=beta.tolist(),masks=v3.bank(releases.load()[1]).astype(int).tolist())
    (out/'run.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,help='new directory for the offline pilot')
    destination = parser.parse_args().output
    if destination.exists():
        parser.error('output already exists')
    run(destination)
