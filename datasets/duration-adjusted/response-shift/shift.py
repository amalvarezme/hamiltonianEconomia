"""Paired observation-shift screen; fresh output directory, no new external data."""
import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter,defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'toy'))
import reach as base

VIEWS=('COL_search','COL_min','MEX_groups','CHL_month')
MODES=('clean','uniform','selective')
CONDITIONS=(('clean','clean'),('uniform','uniform'),('selective','uniform'),('selective','selective'))
N=160


def score(lo,hi,y):
    return hi-lo+20*max(lo-y,y-hi,0.)


def col_interval(view,s,l,kind):
    if view=='COL_search':
        return (0,312) if kind in (0,2) else (s,s)
    return {None:(min(s,l),min(s,l)),0:(0,l),1:(0,s),2:(0,312)}[kind]


def family(rng):
    q0,carry=rng.uniform(.64,.78),rng.uniform(.05,.19)
    templates={v:rng.choice(base.pacific_rates()[c]) for v,c in [('MEX_groups','MEX'),('CHL_month','CHL')]}
    truth=Counter(); observed=defaultdict(Counter); masked=Counter()
    for month in range(3):
        people=[]
        for _ in range(N):
            l=min(185,int(rng.expovariate(1/31)))
            s=max(0,l-rng.randrange(10))+(rng.randrange(14,65) if rng.random()<.30 else 0)
            q=max(.55,min(.85,q0+.045*math.tanh((l-30)/15)))
            key=-math.log(max(rng.random(),1e-15))
            people.append((s,l,key))
            for v in VIEWS:
                age=min(s,l) if v=='COL_min' else s
                if age+26>=base.THRESH[v]: truth[v]+=q*q
        for t in range(2):
            arrived=N*rng.uniform(.08,.22)*carry*(q0 if t==0 else 1.)
            for v in VIEWS:
                if v!='COL_min': truth[v]+=arrived
        for mode in MODES:
            def rank(i):
                s,l,k=people[i]
                return k/(8 if mode=='selective' and s>=52>l else 1)
            order=sorted(range(N),key=rank)
            for v in VIEWS:
                if v.startswith('COL'):
                    kinds=[i%3 for i in range(N//4)]
                else:
                    _,unk,impute=templates[v]
                    kinds=[0]*round(unk*N)+[1]*round(impute*N)
                hide={} if mode=='clean' else dict(zip(order,kinds))
                masked[mode,v]+=len(hide)
                for i,(s,l,_) in enumerate(people):
                    kind=hide.get(i)
                    if v.startswith('COL'):
                        interval=col_interval(v,s,l,kind)
                    elif kind==0:
                        interval=(0,312)
                    else:
                        ref=month+3*(int(templates[v][0][-1])-1) if v=='CHL_month' else 0
                        interval=base.encode(v,s,.5,rates=(0.,float(kind==1)),refmonth=ref)
                    observed[mode,v][interval]+=1
    return ({v:truth[v]*100/(3*N) for v in VIEWS},
            {key:[(a,b,n) for (a,b),n in bins.items()] for key,bins in observed.items()},masked)


def draws(seed,n):
    rng=random.Random(seed)
    for i in range(n):
        yield family(random.Random(rng.getrandbits(62)))


def lock(files):
    return {p.name if p.name!='observed.csv' else p.parent.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    errors=defaultdict(list)
    for truth,views,_ in draws(729041,160):
        for (mode,v),obs in views.items():
            for a,(lo,hi) in base.predict(obs,v)[0].items():
                errors[mode,v,a].append(max(lo-truth[v],truth[v]-hi))
    shifts={k:sorted(x)[math.ceil(.90*(len(x)+1))-1] for k,x in errors.items()}
    receipt=dict(cal=729041,test=729083,sha256=lock([Path(__file__).resolve(),HERE/'DESIGN.md',Path(base.__file__),
                  *[HERE.parent/'pacific'/c/'observed.csv' for c in ('mexico','chile')]]),
                  offsets={'/'.join(k):x for k,x in shifts.items()})
    (out/'calibration-lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
    records=[];targets=[];all_covered=True
    for i,(truth,views,missing) in enumerate(draws(729083,320)):
        for v,y in truth.items():
            targets.append([i,v,y])
            assert missing['selective',v]==missing['uniform',v]
            for mode,cal in CONDITIONS:
                raw=base.predict(views[mode,v],v)[0]
                lo,hi=raw['reach']
                all_covered &= lo-1e-10<=y<=hi+1e-10
                for a,(l,h) in raw.items():
                    mid=(l+h)/2; offset=shifts[cal,v,a]
                    l=max(0.,min(l-offset,mid));h=max(mid,h+offset)
                    records.append([i,v,mode,cal,a,missing[mode,v],l,h])
    base.savecsv(out/'intervals.csv',['family','view','response','calibration','method','masked_records','lower','upper'],records)
    (out/'prediction-lock.json').write_text(json.dumps(lock([out/'calibration-lock.json',out/'intervals.csv']),indent=2)+'\n')
    base.savecsv(out/'truth.csv',['family','view','long_per_100_initial'],targets)
    truth_map={(i,v):y for i,v,y in targets}
    groups=defaultdict(list)
    for i,v,m,c,a,n,l,h in records:
        y=truth_map[i,v]
        groups[v,m,c,a].append((l<=y<=h,h-l,score(l,h,y)))
    summary={k:list(map(statistics.mean,zip(*z))) for k,z in groups.items()}
    base.savecsv(out/'summary.csv',['view','response','calibration','method','coverage','width','interval_score'],
                 [(*k,*z) for k,z in summary.items()])
    rng=random.Random(729109)
    bootstrap=[[rng.randrange(320) for _ in range(320)] for _ in range(2000)]
    result={};passed={}
    for v in VIEWS:
        k=(v,'selective','uniform')
        cv=summary[*k,'reach'][0];passed[v]=cv>=.85;result[v]={}
        for a in ('survival','accounting'):
            diffs=[x[2]-z[2] for x,z in zip(groups[*k,'reach'],groups[*k,a],strict=True)]
            # Rows in each group retain the same family order.
            boot=sorted(sum(diffs[j] for j in ids)/320 for ids in bootstrap)
            result[v][a]=[statistics.mean(diffs),boot[49],boot[1949]]
            passed[v] &= cv>=summary[*k,a][0]-.03 and boot[1949]<0
    verdict=dict(in_envelope_containment=all_covered,view_support=passed,
                 both_colombian_clocks=passed['COL_search'] and passed['COL_min'],
                 all_templates=all(passed.values()),paired_score_contrasts=result)
    (out/'verdict.json').write_text(json.dumps(verdict,indent=2)+'\n')
    print(json.dumps(verdict))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('output',type=Path);run(cli.parse_args().output)
