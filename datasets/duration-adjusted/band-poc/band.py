"""Compare band-only penalties while preserving the same point forecasts."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'neural-poc'))
import neural as base

ARMS = ('none', 'generic', 'H', 'placebo')
GRID = (0., .03, .15, .60)
SEEDS = (41, 67, 89)


def penalty(endpoints, env, arm):
    lo, hi = endpoints.T
    if arm == 'generic':
        width = hi-lo
        return width**2, np.column_stack((-2*width, 2*width))
    if arm in ('H','placebo'):
        delta = np.column_stack((np.minimum(lo-env[:,0],0.),np.maximum(hi-env[:,1],0.)))
        return (delta**2).sum(1),2*delta
    return np.zeros(len(lo)),np.zeros_like(endpoints)


def tune(trials):
    return min(trials,key=lambda t:(t[0],t[1]))


def basis(model, x):
    h=np.tanh(((x-model.mx)/model.sx)@model.w[0]+model.w[1])
    return np.column_stack((h,np.ones(len(h))))


def fit_width(model, h, point, labels, env, arm, strength, seed):
    params=np.vstack((model.w[-2][:,1:],model.w[-1][1:]))
    rng=np.random.default_rng(1000+seed)
    a,b=np.zeros_like(params),np.zeros_like(params)
    for step in range(1,161):
        i=rng.integers(0,len(h),128)
        features=h[i]; z=features@params
        ends=base.head(np.column_stack((point[i],z)))[:,[0,2]]
        y=labels[i]; q=np.array([.05,.95])
        gradient=np.where((1-q)*(ends-y[:,:1])>=q*(y[:,1:]-ends),1-q,-q)
        gradient+=strength*penalty(ends,env[i],arm)[1]
        sigmoid=1/(1+np.exp(-np.clip(z,-60,60)))
        g=features.T@(gradient*sigmoid*np.array([-1.,1.]))/len(i)
        a=.9*a+.1*g;b=.999*b+.001*g*g
        params-=.008*(a/(1-.9**step))/(np.sqrt(b/(1-.999**step))+1e-8)
    return params


def predict(model, width, x):
    h=basis(model,x)
    center=h@np.r_[model.w[-2][:,0],model.w[-1][0]]
    return np.maximum(0.,base.head(np.column_stack((center,h@width)))*model.sy+model.my)


def calibrate(p, offset):
    q=p.copy();m=q[:,1]
    q[:,0]=np.maximum(0,np.minimum(q[:,0]-offset,m))
    q[:,2]=np.maximum(m,q[:,2]+offset)
    return q


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    train,dev,cal=[base.sim(seed,n) for seed,n in ((751101,240),(751103,80),(751107,100))]
    rng=np.random.default_rng(751123)
    ix=np.arange(0,100,2)+rng.integers(0,2,50)
    t=rng.integers(0,48,50)
    frozen={};bank={}
    for c in (0,1):
        x,y,_,bounds=base.prepare(train,c,'B')
        xd,yd,_,_=base.prepare(dev,c,'B')
        xc,yc,_,_=base.prepare(cal,c,'B')
        bx=base.flat(x[:,-24:]);by=base.flat(y[:,-24:])
        bb=base.flat(bounds[:,-24:])
        ctr=bounds.mean(2)
        placebo=base.flat((bounds+(np.roll(ctr,len(ctr)//2,axis=0)-ctr)[:,:,None])[:,-24:])
        for seed in SEEDS:
            model=base.Model(bx,by,bb,seed).fit('none',0.)
            h=basis(model,bx)
            center=h@np.r_[model.w[-2][:,0],model.w[-1][0]]
            def train_head(arm,weight):
                env=(placebo-model.my)/model.sy if arm=='placebo' else model.b
                return fit_width(model,h,center,model.y,env,arm,weight,seed)
            zero=train_head('none',0.)
            for arm in ARMS:
                trials=[]
                for weight in ((0.,) if arm=='none' else GRID):
                    params=train_head(arm,weight) if weight else zero
                    validation=base.worst(predict(model,params,base.flat(xd)),base.flat(yd)).mean()
                    trials.append((float(validation),weight,params))
                val,weight,params=tune(trials)
                p=predict(model,params,xc[ix,t]);ycal=yc[ix,t]
                residual=np.maximum(p[:,0]-ycal[:,0],ycal[:,1]-p[:,2])
                offset=float(np.sort(residual)[math.ceil(.9*51)-1])
                key=(c,seed,arm)
                bank[key]=(model,params,offset)
                endpoints=base.head(np.column_stack((center,h@params)))[:,[0,2]]
                hit=penalty(endpoints,model.b,'H')[0]>0
                frozen[str(key)]=dict(weight=weight,offset=offset,tuning_score=val,
                                tuning_grid={str(w):s for s,w,_ in trials},
                                H_training_activation=float(hit.mean()),
                                median_encoder_sha256=model.fingerprint(),
                                width_sha256=hashlib.sha256(params.tobytes()).hexdigest())
    (out/'fit-lock.json').write_text(json.dumps(dict(settings=frozen,hashes={p.name:sha(p) for p in
                  (HERE/'DESIGN.md',Path(__file__),Path(base.__file__))}),indent=2)+'\n')
    predictions={};truth={}
    for scenario in ('normal','shock'):
        d=base.sim(751109,200,scenario=='shock')
        for c in (0,1):
            x,_,y,_=base.prepare(d,c,'B')
            truth[f'{scenario}-{c}']=y
            for (clock,seed,arm),(model,width,offset) in bank.items():
                if c!=clock:continue
                p=predict(model,width,base.flat(x))
                k=f'{scenario}-{clock}-{seed}-{arm}'
                predictions[k+'-raw']=p.reshape(200,48,3)
                predictions[k+'-cal']=calibrate(p,offset).reshape(200,48,3)
    np.savez_compressed(out/'intervals.npz',**predictions)
    (out/'prediction-lock.json').write_text(json.dumps({p:sha(out/p) for p in ('fit-lock.json','intervals.npz')})+'\n')
    np.savez_compressed(out/'truth.npz',**truth)
    results=assess(predictions,truth,frozen)
    (out/'verdict.json').write_text(json.dumps(results['verdict'],indent=2)+'\n')
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results['summary'][0]),lineterminator='\n');w.writeheader();w.writerows(results['summary'])
    print(json.dumps(results['verdict']))


def assess(predictions,truth,frozen):
    metrics={}
    summary=[]
    for (tag,y) in truth.items():
        for variant in ('raw','cal'):
            for arm in ARMS:
                values=[]
                for seed in SEEDS:
                    k=f'{tag}-{seed}-{arm}-{variant}'
                    l,m,h=np.moveaxis(predictions[k],2,0)
                    assert np.array_equal(m,predictions[f'{tag}-{seed}-none-{variant}'][:,:,1])
                    width=h-l
                    row=np.stack(((l<=y)&(y<=h),width,
                                width+20*np.maximum.reduce([l-y,y-h,np.zeros_like(y)]),np.abs(m-y)))
                    values.append(row.reshape(4,100,2,48).mean(axis=(2,3)))
                a=np.mean(values,axis=0)
                metrics[tag,variant,arm]=a
                summary.append(dict(case=tag,variant=variant,arm=arm,
                    **dict(zip(('coverage','width','score','mae'),map(float,a.mean(1))))))
    primary=metrics['normal-0','cal','H']
    rng=np.random.default_rng(751127)
    ids=rng.integers(0,100,(2000,100)); contrasts={}
    active=any(frozen[str((0,s,'H'))]['weight']>0 and frozen[str((0,s,'H'))]['H_training_activation']>0 for s in SEEDS)
    ok=active and primary[0].mean()>=.85
    for arm in ('none','generic','placebo'):
        comp=metrics['normal-0','cal',arm]
        d=primary-comp
        bounds={metric:[float(d[j].mean()),*np.quantile(d[j,ids].mean(1),[.025,.975]).tolist()]
                for j,metric in ((1,'width'),(2,'score'))}
        contrasts[arm]=bounds
        ok &= d[0].mean()>=-.03 and all(x[2]<0 for x in bounds.values())
    return dict(summary=summary,verdict=dict(primary_pass=bool(ok),active=active,against=contrasts,
        primary_weights=[frozen[str((0,s,'H'))]['weight'] for s in SEEDS]))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);run(p.parse_args().output)
