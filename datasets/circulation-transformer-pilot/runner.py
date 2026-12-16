"""Offline CPU-only flow pilot. Use a fresh directory for each probe and fit."""
import argparse
import csv
import gzip
import hashlib
import io
from itertools import product
import json
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
import torch

import dynamics
import transformer as net
from transformer import CFG, ROOT
import windows

CELLS = tuple(a+b for a,b in product("EUI",repeat=2))


def save(path, rows):
    buff = io.StringIO()
    writer = csv.DictWriter(buff, list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = buff.getvalue().encode()
    path.write_bytes(gzip.compress(data,compresslevel=5,mtime=0) if path.suffix=='.gz' else data)


def read(path):
    with gzip.open(path,'rt',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def rate(shares):
    return 100*shares[:,1]/shares[:,:2].sum(1)


def invariant(p):
    a=p.transpose(0,2,1).copy()-np.eye(3)
    a[:,2]=1
    return np.linalg.solve(a,np.array([[0.],[0.],[1.]]))[:,:,0]


def evaluate(method,seed,test,p):
    if (p.shape!=test['y'].shape or not np.isfinite(p).all() or p.min() < 0 or
            np.max(abs(p.sum(2)-1)) > 1e-9):
        raise ValueError('Invalid output, no postprocessing permitted')
    pi=invariant(p)
    f=pi[:,:,None]*p
    i,j=[0,1,2],[1,2,0]
    ratio=np.max(np.abs(f[:,i,j]-f[:,j,i])/(f[:,i,j]+f[:,j,i]),axis=1)
    ref=invariant(net.smooth(test['x'].mean(axis=1)))
    anchor=np.max(abs(np.einsum('ni,nij->nj',ref,p)-ref),axis=1)
    if method.startswith('ph_') and anchor.max()>1e-9:
        raise ValueError('Broken stationary reference')
    if method.endswith('_0') and ratio.max()>1e-8:
        raise ValueError('Nonzero circulation in reversible forecast')
    prev=rate(test['prev'])
    obs=rate(test['current'])
    pred=rate(np.einsum('ni,nij->nj',test['prev'],p))
    error=100*np.abs(p-test['y']).mean(axis=(1,2))
    if not np.isfinite([obs,pred,error,ratio,anchor]).all():
        raise ValueError('Undefined linked rate or diagnostic')
    return [dict(country=c,period=t,method=method,seed=seed,
                 matrix_mae_pp=error[n],u_mae_pp=abs(obs[n]-pred[n]),
                 u_prev=prev[n],u_actual=obs[n],u_hat=pred[n],
                 row_error=np.max(abs(p[n].sum(1)-1)),anchor_error=anchor[n],
                 kappa=ratio[n],**dict(zip(CELLS,p[n].flat,strict=True)))
            for n,(c,t) in enumerate(test['keys'])]


def probe(out):
    timings=[]
    for freq in ['Q','M']:
        data=windows.load(freq)
        val=data['val']
        stub={k:val[k][:8] for k in ['keys','x']}
        def once(kind,alpha):
            net.fit(data['train'],val,stub,801,kind,alpha,1,dynamics.transition)
        once('markov',1.)
        for kind,alpha in product(CFG['models'],CFG['strengths']):
            tic=perf_counter()
            once(kind,alpha)
            timings.append(dict(freq=freq,kind=kind,alpha=alpha,seconds=perf_counter()-tic))
    estimate=sum(r['seconds'] for r in timings)*CFG['epochs']*len(CFG['seeds'])
    info=dict(device='cpu',threads=1,measurements=timings,serial_seconds=estimate,
              serial_range_seconds=[.8*estimate,1.2*estimate])
    (out/'timing.json').write_text(json.dumps(info,indent=2)+'\n')
    print('Estimated serial seconds',info['serial_range_seconds'])


def train(freq,out):
    data=windows.load(freq)
    test=data['test']
    observed={k:test[k] for k in ('keys','x')}
    predictions,epochs,runtimes=[],[],[]
    start=perf_counter()
    for label,forecast in windows.controls(test['x']).items():
        predictions.extend(evaluate(label,0,test,forecast))
    reference_time=perf_counter()-start
    for kind,alpha in product(CFG['models'],CFG['strengths']):
        for seed in CFG['seeds']:
            tag=dict(kind=kind,alpha=alpha,seed=seed)
            start=perf_counter()
            result,log=net.fit(data['train'],data['val'],observed,seed,kind,alpha,
                               CFG['epochs'],dynamics.transition)
            runtimes.append(dict(**tag,seconds=perf_counter()-start))
            epochs.extend(dict(**tag,**row) for row in log)
            for w,p in result.items():
                prefix=kind if w==alpha else kind+'_frozen'
                predictions.extend(evaluate(f'{prefix}_{round(w*100)}',seed,test,p))
        print(freq,kind,alpha,len(predictions),flush=True)
    save(out/'predictions.csv.gz',predictions)
    save(out/'epochs.csv.gz',epochs)
    save(out/'runtime.csv',runtimes)
    paths=['config.json','runner.py','transformer.py','dynamics.py','windows.py',
           '../international-labour-flows/matrices.csv']
    run=dict(frequency=freq,device='cpu',threads=torch.get_num_threads(),torch=torch.__version__,
             python=platform.python_version(),numpy=np.__version__,seconds_controls=reference_time,
             seconds_fits=sum(r['seconds'] for r in runtimes),
             split_sizes={k:len(v['keys']) for k,v in data.items()},
             hashes={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in paths})
    (out/'run.json').write_text(json.dumps(run,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['probe','Q','M'])
    parser.add_argument('out',type=Path,help='new output directory, never overwrite a previous fit')
    args=parser.parse_args()
    net.configure()
    args.out.mkdir(parents=True,exist_ok=False)
    if args.mode=='probe':
        probe(args.out)
    else:
        train(args.mode,args.out)
