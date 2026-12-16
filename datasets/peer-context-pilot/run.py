"""Timing probe or one complete context pilot model/horizon; output directories must be new."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

import context_model as cm
import design
import networks
import panel
import pilot


def configure():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


def variants(columns):
    return design.scenarios(columns)+['QIE_no_AUS_industry']


def tokens(data, keys, h, values, names, label):
    raw = cm.encode(data, keys, h, values, names)
    if label == 'QIE_no_AUS_industry':
        k = cm.OFFSET+names.index('industry_yoy')
        for j,(c,_) in enumerate(keys):
            if c=='AUS':
                raw[j,:,[k,k+len(names)]]=0
        return raw
    return cm.activate(raw,label,names)


def save(path, rows):
    buff = io.StringIO()
    writer = csv.DictWriter(buff, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path.write_bytes(gzip.compress(buff.getvalue().encode(), compresslevel=5, mtime=0))


def load(path):
    with gzip.open(path,'rt',encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def hashes():
    files = ['context_model.py','run.py','plan.json','design.py','macro.csv','labour.csv']
    previous = ['networks.py','pilot.py','panel.py','config.json','countries.csv',
                'Results/forecasts.csv','raw/manifest.json']
    files += ['../peer-coherence-pilot/'+f for f in previous]
    return {f:hashlib.sha256((cm.ROOT/f).read_bytes()).hexdigest() for f in files}


def train(out, kind, h, variants=None, seeds=None, epochs=None):
    out.mkdir(parents=True, exist_ok=False)
    data, names, values, audit = design.prepare()
    splits = panel.windows(data,h)
    tr, val, (tx,ty,_) = [panel.arrays(data,keys,h) for keys in splits]
    methods = variants if variants is not None else design.scenarios(names)+['QIE_no_AUS_industry']
    runs = seeds or pilot.CFG['seeds']
    n = epochs or pilot.CFG['epochs']
    rows, history, costs = [], [], []
    for label in methods:
        aux = tuple(tokens(data, keys, h, values, names, label) for keys in splits)
        for seed, arm in product(runs, pilot.ARMS):
            start = perf_counter()
            pred, log = cm.fit(kind,arm,seed,tr,val,tx,aux,n,pilot.CFG['penalty'])
            tag = dict(variant=label,h=h,model=kind,arm=arm,seed=seed)
            costs.append(dict(**tag, seconds=perf_counter()-start))
            history.extend(dict(**tag, **r) for r in log)
            outputs = {arm:pred}
            if arm=='C0':
                start = perf_counter()
                outputs['C1'] = networks.reconcile(pred)
                costs.append(dict(tag,arm='C1',seconds=perf_counter()-start))
            for name, results in outputs.items():
                for key,actual,forecast in zip(splits[2],ty,results,strict=True):
                    record = pilot.prediction(h,key,actual,forecast,kind,name,seed)
                    rows.append(dict(variant=label,**record))
        print(kind,h,label,len(rows),flush=True)
    save(out/'forecasts.csv.gz',rows)
    save(out/'history.csv.gz',history)
    pilot.save(out/'runtime.csv',costs)
    info = dict(kind=kind,h=h,epochs=n,seeds=runs,variants=methods,columns=names,
                hashes=hashes(),torch=torch.__version__,numpy=np.__version__,
                seconds=sum(r['seconds'] for r in costs),threads=torch.get_num_threads())
    (out/'run.json').write_text(json.dumps(info,indent=2)+'\n')


def probe(out):
    out.mkdir(parents=True, exist_ok=False)
    data, names, values, audit = design.prepare()
    pilot.save(out/'coverage.csv',audit)
    t,v,_ = panel.windows(data,1)
    tr,val = [panel.arrays(data,keys,1) for keys in (t,v)]
    aux = tuple(tokens(data,keys,1,values,names,'QIE') for keys in (t,v,v[:8]))
    def once(kind,arm):
        cm.fit(kind,arm,801,tr,val,val[0][:8],aux,1,pilot.CFG['penalty'])
    once('GRU','C0')
    seconds = {}
    for kind,arm in product(pilot.CFG['kinds'],pilot.ARMS):
        start = perf_counter()
        once(kind,arm)
        seconds[kind+'_'+arm]=perf_counter()-start
    count = len(variants(names))*len(pilot.CFG['seeds'])*len(pilot.CFG['horizons'])*len(seconds)
    est = np.mean(list(seconds.values()))*count*pilot.CFG['epochs']
    info = dict(cpu_threads=1,timings=seconds,fits=count,serial_seconds=est,
                serial_range_seconds=[0.8*est,1.2*est])
    (out/'timing.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['probe','train'])
    parser.add_argument('out',type=Path)
    parser.add_argument('--model',choices=pilot.CFG['kinds'])
    parser.add_argument('--horizon',choices=pilot.CFG['horizons'],type=int)
    args=parser.parse_args()
    configure()
    if args.stage=='probe':
        probe(args.out)
    elif args.model and args.horizon:
        train(args.out,args.model,args.horizon)
    else:
        parser.error('train requires --model and --horizon')
