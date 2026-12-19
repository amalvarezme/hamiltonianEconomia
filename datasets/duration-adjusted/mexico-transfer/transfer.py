"""Release-ordered Mexican duration-band transfer audit; see DESIGN.md."""
import argparse
from collections import defaultdict
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'toy'))
import reach

SOURCE=ROOT/'pacific/mexico/observed.csv'
MANIFEST=ROOT/'pacific/mexico/sources.json'
METHODS=('reach','accounting','survival','persistence')


def read():
    manifest=json.loads(MANIFEST.read_text())
    dates={r['period']:date.fromisoformat(r['release']) for r in manifest if r['status']=='verified'}
    urls={r['period']:r['url'] for r in manifest}
    data=defaultdict(dict)
    with SOURCE.open() as f:
        for r in csv.DictReader(f):
            p=r['period'];b=r['bin']
            if (p not in dates or r['source']!=urls[p] or r['country']!='MEX' or
                r['unit']!='persons' or b in data[p]): raise ValueError('Unexpected source cell')
            data[p][b]=int(r['value'])
    months=sorted(data)
    if len(months)!=33 or len(dates)!=len(months) or len(manifest)!=len(months): raise ValueError('Snapshot changed')
    for i,p in enumerate(months):
        r=data[p]
        if r['total']<=0 or min(r.values())<0 or sum(r.values())!=2*r['total'] or len(r)!=7: raise ValueError('Bad total/bins')
        if dates[p]<=date.fromisoformat(p+'-01'): raise ValueError('Bad release date')
        if i and (monthno(p)-monthno(months[i-1])!=1 or dates[p]<=dates[months[i-1]]): raise ValueError('Non-contiguous releases')
    return months,dates,data


def monthno(p):
    year,month=map(int,p.split('-'))
    return year*12+month


def target(origin_total,y):
    return 100*y['gt12m']/origin_total,100*(y['gt12m']+y['unknown'])/origin_total


def forecasts(x):
    scale=100/x['total']
    a=(x['gt6_le12m']+x['gt12m'])*scale
    b=a+x['unknown']*scale
    # Unchanged synthetic envelopes, not estimated Mexican rates.
    h=reach.bounds(a,b,.55,.85,4.4)
    acct=reach.bounds(a,b,0.,1.,4.4)
    center=(a+b)/2*.70**2+2.2*(1+.70)
    return dict(reach=h,accounting=acct,survival=(center,center),persistence=target(x['total'],x))


def available(latest_cal_release,issue):
    return latest_cal_release<issue


def grade(interval,y):
    l,h=interval; yl,yh=y
    if l<=yl and yh<=h:return 'full'
    if h<yl or yh<l:return 'disjoint'
    return 'partial'


def alarm(interval,c):
    l,h=interval
    return 'above' if l>c else 'below' if h<c else 'unresolved'


def score_range(interval,y):
    l,h=interval; yl,yh=y
    return h-l+20*max(l-yh,yl-h,0), h-l+20*max(l-yl,yh-h,0)


def adjust(interval,q):
    l,h=interval;m=(l+h)/2
    return max(0,min(l-q,m)),max(m,h+q)


def put(out,name,obj):
    (out/name).write_text(json.dumps(obj,indent=2)+'\n')


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    months,dates,data=read()
    cal=[(months[i],months[i+6]) for i in range(12)]
    rank=math.ceil(.90*(len(cal)+1)); shifts={}
    for a in METHODS:
        errors=[]
        for t,z in cal:
            l,h=forecasts(data[t])[a];yl,yh=target(data[t]['total'],data[z])
            errors.append(max(l-yl,yh-h))
        shifts[a]=sorted(errors)[rank-1]
    latest=max(dates[z] for _,z in cal)
    put(out,'calibration-lock.json',dict(offsets=shifts,rank=rank,calibration_pairs=cal,
        last_calibration_target_release=latest.isoformat(),sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
          for p in (HERE/'DESIGN.md',Path(__file__),ROOT/'toy/reach.py',SOURCE,MANIFEST)}))
    pred=[]
    for i,t in enumerate(months[:-6]):
        if not available(latest,dates[t]): continue
        z=months[i+6]
        for a,raw in forecasts(data[t]).items():
            for variant,lh in [('raw',raw),('calibrated',adjust(raw,shifts[a]))]:
                pred.append([t,str(dates[t]),z,str(dates[z]),a,variant,*lh])
    if not pred: raise ValueError('No eligible origin')
    keys=['origin','issue','target','target_release','method','variant','lo','hi']
    reach.savecsv(out/'forecasts.csv',keys,pred)
    put(out,'prediction-lock.json',{'forecasts_sha256':reach.sha(out/'forecasts.csv'),'calibration_sha256':reach.sha(out/'calibration-lock.json')})
    scored=[]; stats=defaultdict(list)
    for t,issued,z,target_release,a,v,l,h in pred:
        y=target(data[t]['total'],data[z]);g=grade((l,h),y);s=score_range((l,h),y)
        flag=[alarm((l,h),k) for k in (2,5)]
        scored.append([t,z,a,v,*y,g,*s,*flag,*[alarm(y,k) for k in (2,5)]])
        stats[a,v].append((g,h-l,s[0],s[1],*flag))
    reach.savecsv(out/'evaluation.csv',['origin','target','method','variant','observed_lo','observed_hi','grade',
                                        'best_score','worst_score','capacity_2','capacity_5','observed_2','observed_5'],scored)
    report={}
    for (a,v),rows in stats.items():
        grades=[r[0] for r in rows]
        report.setdefault(v,{})[a]=dict(origins=len(rows),full=grades.count('full'),partial=grades.count('partial'),
              disjoint=grades.count('disjoint'),width=statistics.mean(r[1] for r in rows),
              best=statistics.mean(r[2] for r in rows),worst=statistics.mean(r[3] for r in rows),
              planning_above_2=sum(r[4]=='above' for r in rows),planning_above_5=sum(r[5]=='above' for r in rows))
    ra=report['calibrated']['reach']
    ok=(ra['full']/ra['origins']>=.90 and all(ra['width']<report['calibrated'][a]['width']
        and ra['worst']<=report['calibrated'][a]['worst'] for a in METHODS if a!='reach'))
    put(out,'results.json',dict(first_origin=pred[0][0],last_origin=pred[-1][0],screen_pass=ok,summary=report))
    print(json.dumps(dict(first_origin=pred[0][0],last_origin=pred[-1][0],screen_pass=ok,summary=report['calibrated'])))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);run(p.parse_args().output)
