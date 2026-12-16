"""Post-hoc matched H control: only remove economic values; retain masks and loss."""
import argparse
import csv
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

import monthly
import rates
from rates import ROOT, pilot
from study import SEEDS, EPOCHS


def mask(split):
    x=split['x'].copy()
    x[:,6:,:]=0
    return dict(split,x=x)


def original(h):
    path=ROOT/('RateResults' if h else 'MonthlyResults')/'forecasts.csv'
    fixed={}
    with path.open() as f:
        for row in csv.DictReader(f):
            if h and (row['arm']!='energy' or int(row['h'])!=h):
                continue
            if not h and row['method']!='energy':
                continue
            key=(row['country'],row['target']) if h else ('COL',row['month'])
            fixed[key,int(row['seed'])]=float(row['u_hat'] if h else row['u'])
    return fixed


def run(out):
    out.mkdir(exist_ok=False,parents=True)
    rows,log,ledger=[],[],[]
    tic=perf_counter()
    for h in [1,4,None]:
        freq='Q' if h else 'M'
        tr,val,test=rates.prepare(h) if h else monthly.splits(monthly.series())
        keys=[(c,rates.panel.quarter(t)) for c,t in test['keys']] if h else [
            ('COL',monthly.month(t)) for t in test['keys']]
        full=original(h)
        anchor=test['b'][:,2]
        labels=test['y'][:,2]
        errors=[]
        for seed in SEEDS:
            blind={'x':test['x'],'b':test['b']}
            fit,terms,history=rates.fit(mask(tr),mask(val),mask(blind),seed,'energy',EPOCHS)
            if np.any(terms[:,6:]!=0):
                raise ValueError('Inactive branch contributing')
            pred=fit[:,2]
            observed=np.array([full[key,seed] for key in keys])
            def loss(y):
                return abs(y-labels),abs(anchor+np.clip(y-anchor,-rates.CFG["radius_pp"],rates.CFG["radius_pp"])-labels)
            errors.append([loss(observed),loss(pred)])
            log.extend(dict(frequency=freq,h=h or 1,seed=seed,**r) for r in history)
            for (c,t),target,u,v in zip(keys,labels,observed,pred,strict=True):
                ledger.append(dict(frequency=freq,h=h or 1,country=c,date=t,seed=seed,
                                   actual=target,with_values=u,masks_only=v))
        for ix,treatment in enumerate(['energy','guarded']):
            for scope in (['ALL',*sorted(rates.panel.SURVEYS)] if h else ['COL']):
                use=[c==scope or scope=='ALL' for c,t in keys]
                a,b=np.mean(np.array(errors)[:,:,ix,:][:,:,use],axis=(0,2))
                rows.append(dict(frequency=freq,h=h or 1,method=treatment,country=scope,
                                 with_values=a,masks_only=b,delta_pp=a-b))
    for name,table in [('scores',rows),('history',log),('forecasts',ledger)]:
        pilot.save(out/(name+'.csv'),table)
    print('Matched diagnostic seconds:',perf_counter()-tic)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    run(parser.parse_args().out)
