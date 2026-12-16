"""Matched origin-only rate pilot; usage: study.py probe|run NEW_FOLDER."""
import argparse
from collections import defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
import torch

import rates
from rates import ROOT, CFG, GROUPS, pilot, panel, networks

SEEDS=pilot.CFG['seeds']
EPOCHS=pilot.CFG['epochs']
HORIZONS=pilot.CFG['horizons']


def paired(a,b,h):
    result=pilot.compare(a,b,h)
    return dict(result,screen_absolute=bool(result['upper95_pp']<CFG['absolute_margin_pp']),
                screen_relative=bool(result['margin_adjusted_upper95_pp']<0))


def diagnostics(h,test,seed,arm,out,terms):
    b=test['b']
    # The model is additive up to the rate clamp; each component has a fixed zero reference.
    attribution=rates.explain(b,terms,CFG['radius_pp'])
    actual=rates.protect(out,b[:,2])[:,2]
    if not np.allclose(b[:,2]+attribution.sum(1),actual,atol=1e-10,rtol=0):
        raise ValueError('Attribution does not reconstruct the guarded output')
    for (c,t),base,raw,guard,pieces in zip(test['keys'],b[:,2],out[:,2],actual,attribution,strict=True):
        yield dict(h=h,country=c,target=panel.quarter(t),arm=arm,seed=seed,
                   reference=base,raw=raw,guarded=guard,**{'contribution_'+k:v for k,v in zip(GROUPS,pieces,strict=True)})


def run_one(h):
    start=perf_counter()
    train,val,test=rates.prepare(h)
    runtime=[dict(h=h,method='features_and_controls',seed=0,seconds=perf_counter()-start)]
    rows,curves,explain=[],[],[]
    b=test['b']
    blind={k:test[k] for k in ('x','b')}
    def add(method,values,seed=0):
        for key,y,p in zip(test['keys'],test['y'],values,strict=True):
            rows.append(pilot.prediction(h,key,y,p,'pilot',method,seed))

    for tag,u in test['controls'].items():
        add(tag,[(None,None,v) for v in u])
    add('raw_anchor',test['raw'])
    add('protected',b)
    add('project_anchor',networks.reconcile(test['raw']))
    for seed,arm in product(SEEDS,CFG['variants']):
        start=perf_counter()
        pred,terms,log=rates.fit(train,val,blind,seed,arm,EPOCHS)
        add(arm,pred,seed)
        if arm=='free':
            add('post',networks.reconcile(pred),seed)
            add('fixed_free',rates.close(pred,b[:,2]),seed)
        if arm in ('free','energy','permuted','isotropic','exact','masks'):
            guarded=rates.protect(pred,b[:,2])
            if np.max(abs(guarded[:,2]-b[:,2]))>CFG['radius_pp']+1e-10:
                raise ValueError('Correction radius exceeded')
            add('guarded' if arm=='energy' else 'guarded_'+arm,guarded,seed)
            explain.extend(diagnostics(h,test,seed,arm,pred,terms))
        runtime.append(dict(h=h,method=arm,seed=seed,seconds=perf_counter()-start))
        curves.extend(dict(h=h,method=arm,seed=seed,**r) for r in log)
    return dict(forecasts=rows,history=curves,explanations=explain,runtime=runtime)


def evaluate(rows,h):
    groups=defaultdict(list)
    for r in rows:
        groups[r['arm']].append(r)
    reference={(r['country'],r['target']):r['u_hat'] for r in groups['protected']}
    countries=sorted(panel.SURVEYS)
    dates=sorted({t for c,t in reference})
    summary,by_country,contrasts=[],[],[]
    loss={}
    for method,items in groups.items():
        seeds=[0] if method in test_controls() else SEEDS
        index={(r['country'],r['target'],r['seed']):r for r in items}
        if len(index)!=len(items) or set(index)!=set(product(countries,dates,seeds)):
            raise ValueError('Observation or seed mismatch: '+method)
        def describe(records):
            move=[abs(r['u_hat']-reference[r['country'],r['target']]) for r in records]
            return dict(h=h,method=method,targets=len(records)//len(seeds),**pilot.metrics(records),
                        mean_move_pp=np.mean(move),max_move_pp=max(move),
                        at_radius_pct=100*np.mean(np.isclose(move,CFG['radius_pp'],rtol=0,atol=1e-9)))
        summary.append(describe(items))
        for country in countries:
            by_country.append(dict(country=country,**describe([r for r in items if r['country']==country])))
        loss[method]=np.array([[np.mean([abs(index[c,t,s]['u_hat']-index[c,t,s]['u'])
                                         for s in seeds]) for t in dates] for c in countries])
    comparisons=['protected','B1','B2','B3','free','post','fixed_free','exact','isotropic',
                 'permuted','masks','guarded_isotropic','guarded_permuted','guarded_exact','guarded_masks']
    for a,b in product(['energy','guarded','exact','soft','post','protected','free','guarded_free'],comparisons):
        if a==b:
            continue
        delta=(loss[a]-loss[b]).mean(1)
        contrasts.append(dict(h=h,method=a,reference=b,country_wins=int((delta < -1e-10).sum()),
                              **paired(loss[a].mean(0),loss[b].mean(0),h)))
    return dict(scores=summary,countries=by_country,paired=contrasts)


def test_controls():
    return ('B0','B1','B2','B3','B4','raw_anchor','protected','project_anchor')


def probe(out):
    start=perf_counter()
    tr,val,_=rates.prepare(1)
    setup=perf_counter()-start
    stub={k:val[k][:8] for k in ['x','b']}
    rates.fit(tr,val,stub,801,'free',1)
    records={}
    for arm in CFG['variants']:
        start=perf_counter()
        rates.fit(tr,val,stub,801,arm,1)
        records[arm]=perf_counter()-start
    seconds=(setup+sum(records.values())*EPOCHS*len(SEEDS))*len(HORIZONS)
    info=dict(one_epoch_seconds=records,setup_one_horizon=setup,expected_seconds=seconds,
              serial_range_seconds=[seconds*.8,seconds*1.2],device='cpu',threads=1)
    (out/'timing.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)


def execute(out):
    files=defaultdict(list)
    for h in HORIZONS:
        results=run_one(h)
        results.update(evaluate(results['forecasts'],h))
        for k,v in results.items():
            files[k].extend(v)
    for k,v in files.items():
        pilot.save(out/(k+'.csv'),v)
    prior='../peer-coherence-pilot/'
    context='../peer-context-pilot/'
    paths=['rates.py','settings.json','study.py']+[prior+f for f in
           ['panel.py','controls.py','networks.py','pilot.py','config.json','raw/manifest.json','Results/forecasts.csv']]
    paths+=[context+f for f in ['labour.csv','macro.csv','context_model.py','design.py','plan.json']]
    info=dict(python=platform.python_version(),torch=torch.__version__,numpy=np.__version__,
              device='cpu',threads=torch.get_num_threads(),epochs=EPOCHS,seeds=SEEDS,
              fits=len(SEEDS)*len(HORIZONS)*len(CFG['variants']),
              hashes={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in paths},
              seconds=sum(r['seconds'] for r in files['runtime']))
    (out/'run.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info['fits'],'fits;',info['seconds'],'seconds')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['probe','run'])
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output.mkdir(parents=True,exist_ok=False)
    (probe if args.mode=='probe' else execute)(args.output)
