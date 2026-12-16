"""Colombia: separate one-month, prior-year seasonal check. No aggregate flow labels."""
import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import io
from itertools import product
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

import rates as r
from rates import ROOT, CFG, networks, pilot
from study import SEEDS,EPOCHS

ARMS=('free','exact','soft','isotropic','energy','permuted','masks')
PERIOD=12
NAMES=['participation','employment','unemployment']


def series():
    raw=ROOT/'monthly_raw'
    panel=defaultdict(dict)
    breaks=set()
    codes=['EAP_DWAP','EMP_DWAP','UNE_DEAP']
    for record in json.loads((raw/'manifest.json').read_text()):
        blob=gzip.decompress((raw/record['file']).read_bytes())
        if hashlib.sha256(blob).hexdigest()!=record['sha256']:
            raise ValueError('Monthly snapshot hash mismatch')
        for row in csv.DictReader(io.StringIO(blob.decode('utf-8-sig'))):
            if row['source']!='BA:358' or row['time']>'2025M12':
                continue
            if (row['ref_area'],row['sex'],row['classif1'])!=('COL','SEX_T','AGE_YTHADULT_YGE15'):
                raise ValueError('Incompatible survey universe')
            y,m=map(int,row['time'].split('M'))
            t=y*12+m-1
            code=row['indicator'][:8]
            if row['obs_status']=='B':
                breaks.add(t)
            if code in panel[t] or row['obs_status'] not in ('','B'):
                raise ValueError((t,code))
            panel[t][code]=float(row['obs_value'])
    return {t:([row[c] for c in codes],t in breaks) for t,row in panel.items()}


def regression(history):
    """Three separate lag-12 regressions, SARIMA(1,0,0)x(1,0,0)[12] conditional errors."""
    if len(history[-1])<24:
        raise ValueError('Need two complete years since last break')
    segments=[v for v in history if len(v)>PERIOD]
    lags=np.concatenate([s[:-PERIOD] for s in segments])
    target=np.concatenate([s[PERIOD:] for s in segments])
    # y_s, x_s depend on rates at s and s-12 only; reset presample errors to zero.
    W=r.controls._INNOVATION_WEIGHTS
    pred=[]
    for k in range(3):
        keep=[j for j in range(3) if j!=k]
        mu=lags[:,keep].mean(0)
        sd=lags[:,keep].std(0).clip(.5)
        mean=target[:,k].mean()
        obs=np.column_stack((target[:,k]-mean,np.ones(len(lags)),(lags[:,keep]-mu)/sd))
        filtered=[obs]
        for lag in (1,12,13):
            shifted=np.zeros_like(obs)
            start=0
            for s in segments:
                stop=start+len(s)-12
                if stop-start>lag:
                    shifted[start+lag:stop]=obs[start:stop-lag]
                start=stop
            filtered.append(shifted)
        f=(W @ np.stack(filtered).reshape(4,-1)).reshape(len(W),-1,4)
        y,x=f[:,:,:1],f[:,:,1:]
        xt=x.swapaxes(1,2)
        beta=np.linalg.solve(xt@x+np.diag([0.,.1,.1]),xt@y)
        obj=((y-x@beta)**2).sum((1,2))+.1*(beta[:,1:,0]**2).sum(1)
        obj+=.25*max(float(target[:,k].var()),1)*(W[:,1:3]**2).sum(1)
        b=int(obj.argmin())
        coef=beta[b,:,0]
        last=obs[-(len(segments[-1])-12):]
        resid=np.r_[0.,last[:,0]-last[:,1:]@coef]
        exog=(segments[-1][-12,keep]-mu)/sd
        pred.append(mean+coef[0]+exog@coef[1:]-W[b,1:]@resid[[-1,-12,-13]])
    return np.clip(pred,0.,100.)


def splits(z):
    ctx=r.design.read_context(r.panel.read())
    columns=CFG['features']
    values={k:[row[n] for n in columns] for k,row in ctx.items()}
    qdata=r.panel.read()
    results=[]
    for year0,year1 in [(2007,2018),(2019,2021),(2024,2025)]:
        keys=[];raw=[];history8=[]
        for t in range(year0*12,(year1+1)*12):
            if t not in z or z[t][1] or t-24 not in z or any(
                    k not in z or z[k][1] for k in range(t-23,t)):
                continue
            segments,_=r.panel.history(z,t-1)
            keys.append(t)
            raw.append(regression(segments))
            history8.append(segments[-1][-8:])
        raw=np.array(raw)
        b=r.close(raw,raw[:,2])
        x=np.zeros((len(keys),len(r.GROUPS),40))
        x[:,0,0]=1
        x[:,1,:24]=np.clip((np.array(history8)-b[:,None]).reshape(len(x),24)/5,-3,3)
        x[np.arange(len(keys)),2,np.array(keys)%12]=1
        x[:,4,:3]=np.clip((b-np.array(history8)[:,-1])/5,-3,3)
        # Retain the four prior economic time series at native quarterly frequency.
        # Q token 7 uses the quarter BEFORE the quarter of the last observed month.
        qkeys=[('COL',(t-1)//3+1) for t in keys]
        info=r.cm.encode(qdata,qkeys,1,values,columns)
        x[:,5,:]=info[:,:,r.cm.OFFSET+len(columns):].reshape(len(x),40)
        x[:,6:,:8]=info[:,:,r.cm.OFFSET:r.cm.OFFSET+len(columns)].transpose(0,2,1)
        results.append(dict(keys=keys,x=x,b=b,raw=raw,y=np.array([z[t][0] for t in keys]),
                            w=np.ones(len(x))/len(x),seasonal=np.array([z[t-12][0][2] for t in keys])))
    return results


def trial(out,probe=False):
    start=perf_counter()
    z=series()
    tr,val,test=splits(z)
    blind={k:test[k] for k in ('x','b')}
    print('Training / validation / test:',[len(d['keys']) for d in (tr,val,test)])
    setup=perf_counter()-start
    if probe:
        stub={k:val[k][:6] for k in blind}
        r.fit(tr,val,stub,801,'free',1)
        one=perf_counter()
        for arm in ARMS:
            r.fit(tr,val,stub,801,arm,1)
        print('Estimated seconds:',setup+(perf_counter()-one)*EPOCHS*len(SEEDS))
        return
    out.mkdir(parents=True,exist_ok=False)
    preds=defaultdict(list)
    logs=[]; effects=[]
    base=test['b'][:,2]
    for arm,seed in product(ARMS,SEEDS):
        p,terms,history=r.fit(tr,val,blind,seed,arm,EPOCHS)
        logs.extend(dict(arm=arm,seed=seed,**entry) for entry in history)
        preds[arm].append(p)
        if arm=='free':
            preds['post'].append(networks.reconcile(p))
            preds['fixed_free'].append(r.close(p,base))
        if arm in ('energy','isotropic','free','exact'):
            guarded=r.protect(p,base)
            preds['guarded_'+arm].append(guarded)
            contributions=r.explain(test['b'],terms,CFG['radius_pp'])
            np.testing.assert_allclose(contributions.sum(1)+base,guarded[:,2],atol=1e-10,rtol=0)
            for t,parts in zip(test['keys'],contributions,strict=True):
                effects.append(dict(arm=arm,seed=seed,month=month(t),**dict(zip(r.GROUPS,parts,strict=True))))
    preds.update(raw_anchor=[test['raw']],protected=[test['b']],
                 seasonal=[np.array([z[t-12][0] for t in test['keys']])])
    forecasts=[]; scores=[]; losses={}
    for method,matrices in preds.items():
        x=np.array(matrices)
        errors=np.abs(x-test['y'])
        losses[method]=errors[:,:,2].mean(0)
        residual=np.abs(x[:,:,1]-x[:,:,0]*(1-x[:,:,2]/100))
        scores.append(dict(method=method,mae_u=errors[:,:,2].mean(),mae_p=errors[:,:,0].mean(),
                           mae_e=errors[:,:,1].mean(),mean_gap=residual.mean(),
                           incoherent_pct=100*np.mean(residual>pilot.CFG['incoherence_pp']),
                           max_move_pp=np.max(abs(x[:,:,2]-base))))
        for seed,p in zip(SEEDS if len(x)>1 else [0],matrices,strict=True):
            for t,a,y in zip(test['keys'],p,test['y'],strict=True):
                forecasts.append(dict(method=method,seed=seed,month=month(t),p=a[0],e=a[1],u=a[2],
                                      observed_p=y[0],observed_e=y[1],observed_u=y[2]))
    rng=np.random.default_rng(pilot.CFG['bootstrap_seed'])
    n=len(base)
    if n!=24:
        raise ValueError("This two-block pilot requires exactly 24 targets")
    idx=((rng.integers(n,size=(5000,2,1))+np.arange(12))%n).reshape(-1,n)
    pairs=[]
    for a,b in product(['guarded_energy','energy','exact','post','protected','guarded_free'],
                       ['seasonal','protected','free','post','isotropic','guarded_isotropic']):
        if a==b:
            continue
        d=losses[a]-losses[b]
        pairs.append(dict(method=a,reference=b,dates=n,delta_mae_pp=d.mean(),
                          upper95_pp=np.quantile(d[idx].mean(1),.95),
                          adjusted_upper95_pp=np.quantile((d-.05*losses[b])[idx].mean(1),.95)))
    for name,items in [('forecasts',forecasts),('history',logs),('scores',scores),
                       ('paired',pairs),('attributions',effects)]:
        pilot.save(out/(name+'.csv'),items)
    print('Elapsed seconds:',perf_counter()-start)


def month(t):
    return f'{t//12}-{1+t%12:02d}'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--probe',action='store_true')
    args=parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    trial(args.out,args.probe)
