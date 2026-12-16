"""Descriptive signed stability of exact, post-guard residual attributions."""
from collections import defaultdict
import csv
import numpy as np

from rates import ROOT, pilot, GROUPS


def sign(values):
    if min(values)>1e-10:
        return 1
    if max(values)<-1e-10:
        return -1
    return 0


def calculate():
    with (ROOT/'RateResults/explanations.csv').open() as f:
        dates=defaultdict(dict)
        for r in csv.DictReader(f):
            key=int(r['h']),r['country'],r['arm'],r['target']
            v=[float(r['contribution_'+k]) for k in GROUPS]
            if abs(float(r['guarded'])-float(r['reference'])-sum(v))>1e-10:
                raise ValueError('Incomplete explanation')
            if int(r['seed']) in dates[key]:
                raise ValueError('Duplicate attribution')
            dates[key][int(r['seed'])]=v
    panel=defaultdict(list)
    for (h,c,arm,t),by_seed in dates.items():
        if sorted(by_seed)!=pilot.CFG['seeds']:
            raise ValueError('Unpaired seeds')
        for group,values in zip(GROUPS,zip(*by_seed.values()),strict=True):
            for scope in (c,'ALL'):
                panel[h,scope,arm,group].append(values)
    results=[]
    for (h,c,arm,group),values in sorted(panel.items()):
        active=sum(max(map(abs,v))>1e-10 for v in values)
        consensus=[sign(v) for v in values]
        results.append(dict(h=h,country=c,arm=arm,feature=group,dates=len(values),
                            active=active,agreed=sum(bool(s) for s in consensus),
                            positive=consensus.count(1),negative=consensus.count(-1),
                            mean_pp=np.mean(values),mean_abs_pp=np.mean(np.abs(values)),
                            mean_seed_sd=np.std(values,axis=1,ddof=1).mean()))
    return results


if __name__=='__main__':
    pilot.save(ROOT/'RateResults/stability.csv',calculate())
