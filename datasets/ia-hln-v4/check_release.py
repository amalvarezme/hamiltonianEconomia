"""Audit observable net cycles, not latent scores or individual trajectories."""
import csv
import gzip
from collections import Counter

import numpy as np
import torch as t

import joint as j
import intervals
import pilot_ia as old


def direction(z):
    return np.where(abs(z)>j.TOL, np.sign(z), 0.)


def classify(low,high,valid):
    sign = np.full(len(low),np.nan)
    sign[(abs(low)<=j.TOL)&(abs(high)<=j.TOL)] = 0
    sign[low>j.TOL] = 1
    sign[high < -j.TOL] = -1
    sign[~valid] = np.nan
    return sign


def certified(d):
    return classify(d['lo'].numpy(),d['hi'].numpy(),d['valid'].numpy())


def edge_sign(d):
    # Outer approximation: allow each edge to reach its maximum independently.
    lower,upper = [],[]
    visible = t.tensor(d['shown'])
    for i in range(3):
        w = t.zeros_like(visible)
        w[:,i,(i+1)%3] = 1
        w[:,(i+1)%3,i] = -1
        l,h,valid = intervals.support(w,visible,*[t.tensor(x) for x in d['box']])
        lower.append(l.numpy())
        upper.append(h.numpy())
    def ring(net):
        return np.minimum(0,np.max(net,0))+np.maximum(0,np.min(net,0))
    result = classify(ring(lower),ring(upper),valid.numpy())
    complete = np.isfinite(d['shown']).all((1,2))
    result[complete] = direction(d['truth'].numpy()[complete])
    return result


def refinements(d):
    """Use hidden answers only for ex post nesting tests, one possible next cell at a time."""
    missing = np.isnan(d['shown']) & np.isfinite(d['actual'])
    idx,rows,cols = np.nonzero(missing & d['valid'].numpy()[:,None,None])
    visible = d['shown'][idx].copy()
    visible[np.arange(len(idx)),rows,cols] = d['actual'][idx,rows,cols]
    lo,hi,ok = j.bottleneck.interval(visible,*[x[idx] for x in d['box']])
    if (d['inside'].numpy()[idx]&~ok).any():
        raise AssertionError('An admissible disclosure became infeasible')
    ind = idx[ok]
    if (lo[ok]<d['lo'].numpy()[ind]-j.TOL).any() or (hi[ok]>d['hi'].numpy()[ind]+j.TOL).any():
        raise AssertionError('Revealing a cell expanded the feasible cycle range')
    return dict(idx=ind,lo=lo[ok],hi=hi[ok],incompatible=int((~ok).sum()))


def audit_cycles(d,split):
    truth = direction(d['truth'].numpy())
    carry = np.where(np.isnan(d['shown']),d['last'],d['shown'])
    policies = {'joint':certified(d),'independent':edge_sign(d),
                'carry':direction(j.bottleneck.current(carry)),
                'sum_carry':direction(j.signed_sum(carry))}
    for tag,guess in policies.items():
        active = np.isfinite(guess)
        known = d['known'].numpy()
        wrong = active & (guess!=truth) & known
        if tag=='joint' and (wrong & d['inside'].numpy()).any():
            raise AssertionError('Incorrect cycle inside the maintained box')
        yield dict(split=split,policy=tag,n=len(guess),strict=int((abs(guess)==1).sum()),
            zero=int((guess==0).sum()),abstain=int((~active).sum()),
            wrong=int(wrong.sum()) if known.all() else None,
            wrong_strict=int((wrong & (abs(guess)==1)).sum()) if known.all() else None,
            observed_nonzero=int((truth!=0).sum()) if known.all() else None,
            inside=int(d['inside'].sum()) if known.all() else None)


def stocks(r,c):
    """Sharp signed net-cycle limits for a different problem: both margins only."""
    r,c = np.asarray(r,dtype=float),np.asarray(c,dtype=float)
    if np.any(r<0) or np.any(c<0) or not np.isclose(r.sum(),c.sum()) or r.sum()<=0:
        raise ValueError('Invalid margins')
    def clockwise(origin,destination):
        diff = origin-destination
        offset = np.array([0.,diff[1],-diff[0]])
        return max(0.,min(origin-offset)+min(offset))*100/origin.sum()
    return -clockwise(c,r),clockwise(r,c)


def colombia():
    for country,start,end,r,c in old.bounds.stock_steps(old.bounds.panel.release()):
        if country=='COL':
            lo,hi = stocks(r,c)
            yield dict(kind='hypothetical',label=start+'-'+end,lo=lo,hi=hi,actual=None)
    with (old.bounds.FLOW_PATH.parent/'colombia_historical.csv').open() as f:
        for row in csv.DictReader(f):
            a = np.array([float(row[k]) for k in j.releases.CELL_ORDER]).reshape(3,3)
            lo,hi = stocks(a.sum(1),a.sum(0))
            yield dict(kind='rounded_mean',label=row['stratum'],lo=lo,hi=hi,
                       actual=j.bottleneck.current(a[None])[0])


def earlier(split):
    def rows(which):
        path = j.ROOT.parent/'ia-hln-v3'/'Results'/f'{split}_{which}.csv.gz'
        with gzip.open(path,'rt') as f:
            for r in csv.DictReader(f):
                if r['arm']=='v3':
                    yield (r['encoder'],r['seed'],r['country'],r['target']),r
    lookup = {k:float(r['shift']) for k,r in rows('full')}
    grouped = {}
    for k,r in rows('partial'):
        counts = grouped.setdefault(k[:2],Counter())
        counts['n']+=1
        if r['applied']=='1':
            counts['issued']+=1
            counts['frozen_wrong']+=int(r['wrong_sign'])
            flip = lookup[k]*float(r['shift'])<0
            counts['flip']+=flip
            counts['inside_flip']+=flip and r['inside']=='1'
    for (enc,seed),count in grouped.items():
        yield dict(split=split,encoder=enc,seed=seed,**count)
