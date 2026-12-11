"""Two-quarter Hamiltonian support bounds on synthetic search-duration stocks."""
import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parent
EU=ROOT.parent/'europe/observed/observations.csv'
EU_BINS=[('M_LT1',0,3),('M1-2',4,12),('M3-5',13,25),('M6-11',26,51),
         ('M12-17',52,77),('M18-23',78,103),('M24-47',104,207),('M_GE48',208,312)]
BALKANS=('SRB','MKD','BIH','MNE')
VIEWS=('COL_search','COL_min','MEX_groups','CHL_month','PER_uninterrupted',*BALKANS)
METHODS=('reach','accounting','survival')
N=160
THRESH={v:(57 if v=='CHL_month' else 53 if v in ('MEX_groups','PER_uninterrupted') else 52) for v in VIEWS}


@lru_cache
def masks():
    by=defaultdict(dict)
    with EU.open() as f:
        for r in csv.DictReader(f):
            if r['unit']=='thousand_persons' and r['bin'] in {b[0] for b in EU_BINS}|{'TOTAL'}:
                by[r['country'],r['period']][r['bin']]=(bool(r['value']),r['quality'])
    return {g:[(t,row) for (iso,t),row in sorted(by.items()) if iso==g and row['TOTAL'][0]] for g in BALKANS}


@lru_cache
def pacific_rates():
    grouped=defaultdict(lambda:defaultdict(dict))
    for country,folder in [('MEX','mexico'),('CHL','chile')]:
        with (ROOT.parent/'pacific'/folder/'observed.csv').open() as f:
            for r in csv.DictReader(f):
                if r['bin'] in ('unknown','total'):
                    grouped[country,r['period']][r['clock']][r['bin']]=float(r['value'])
    rates=defaultdict(list)
    for (country,period),clocks in sorted(grouped.items()):
        if country=='MEX':
            vals=next(iter(clocks.values()))
            rates[country].append((period,vals['unknown']/vals['total'],0.))
        else:
            a=clocks['search_months_known_dates']; b=clocks['search_months_june_if_prior_year']
            rates[country].append((period,b['unknown']/a['total'],max(0.,(a['unknown']-b['unknown'])/a['total'])))
    return rates


def encode(view,age,u,flags=None,rates=(0.,0.),refmonth=0):
    if view in BALKANS:
        j=next(i for i,(_,lo,hi) in enumerate(EU_BINS) if lo<=age<=hi)
        present,flag=flags[EU_BINS[j][0]]
        if not present:
            hidden=[b for b in EU_BINS if not flags[b[0]][0]]
            return hidden[0][1],hidden[-1][2]  # conservative hull of suppressed cells
        if 'u' in flag: return EU_BINS[max(j-1,0)][1],EU_BINS[min(j+1,7)][2]
        return EU_BINS[j][1:]
    if view=='MEX_groups':
        if u<rates[0]: return 0,312
        return next((lo,hi) for lo,hi in [(0,4),(5,13),(14,26),(27,52),(53,312)] if lo<=age<=hi)
    if view=='CHL_month':
        if u<rates[0]: return 0,312
        month=age*12//52
        if u<sum(rates):
            start_year=(refmonth-month)//12
            minmonths=max(0,refmonth-(start_year*12+11));maxmonths=refmonth-start_year*12
            return math.ceil(minmonths*52/12),math.ceil((maxmonths+1)*52/12)-1
        return next((lo,hi) for lo,hi in [(0,4),(5,12),(13,25),(26,51),(52,56),(57,312)] if lo<=age<=hi)
    if view=='PER_uninterrupted':
        if age<1 or age>98: return 0,312
        if age<=4: return 1,4
        return (5,9) if age<=9 else (10,312)
    return age,age


def eligible(obs,cut,steps):
    return (sum(w for lo,hi,w in obs if lo+13*steps>=cut),
            sum(w for lo,hi,w in obs if hi+13*steps>=cut))


def bounds(a,b,l,h,entry_cap):
    # Positive terminal mass: the one-step support is q*p, plus entry support.
    low,high=a,b
    for _ in range(2): low,high=l*low,h*high+entry_cap
    return low,high


def linear_program(a,b,l,h,e):
    # Primal flow LP in *masses*, not a reimplementation of the backward recursion.
    cons=f"""x0 >= {a}; x0 <= {b}; x1 >= {l} x0; x1 <= {h} x0;
    x2 >= {l} x1; x2 <= {h} x1; b1 <= {e}; b2 <= {e}; y >= {l} b1; y <= {h} b1;"""
    vals=[]
    for direction in ('min','max'):
        p=subprocess.run(['lp_solve'],input=f'{direction}: x2+y+b2;\n'+cons,
                         text=True,capture_output=True,check=True)
        val=re.search(r'Value of objective function:\s*([-+\d.eE]+)',p.stdout)
        if not val: raise ValueError(p.stdout)
        vals.append(float(val[1]))
    return vals


def simulated(seed,carry,stress=False):
    rng=random.Random(seed)
    qbase=rng.uniform(.64,.78) if not stress else .94
    extra=rng.uniform(.05,.19) if not stress else .43
    restart=rng.uniform(0,.13)
    truth=Counter(); origin={v:Counter() for v in VIEWS}
    mask_id={}
    rates={v:rng.choice(pacific_rates()[g]) for v,g in [("MEX_groups","MEX"),("CHL_month","CHL")]}
    diagnostic=[]
    for g in BALKANS:
        period,flags=rng.choice(masks()[g]); mask_id[g]=(period,flags)
    for month in range(3):
        previous_workers=0
        for j in range(N):
            jobless=min(185,int(rng.expovariate(1/31)))
            before=rng.randrange(14,65) if rng.random()<.30 else 0
            # Search may start during employment OR after job loss.
            first=rng.random()<.11
            search=max(0,jobless-rng.randrange(0,10)) + int(carry and not first)*before
            continuous=rng.randrange(search+1) if rng.random()<.17 else search
            previous_workers+=not first
            clock=min(search,jobless) if not first else search
            q=max(.55,min(.85,qbase+.045*math.tanh((jobless-30)/15))) if not stress else qbase
            retained=q*q
            u=rng.random()
            for v in VIEWS:
                if first and v.startswith("COL_"): continue
                age=clock if v in (*BALKANS,'COL_min') else continuous if v=='PER_uninterrupted' else search
                pair=encode(v,age,u,mask_id[v][1] if v in BALKANS else None,rates.get(v,(None,0.,0.))[1:],month+3*(int(rates['CHL_month'][0][-1])-1))
                if v=='MEX_groups':
                    # Residual ambiguity due to grouping alone (no simulated missingness).
                    fine=(age,age); grouped=encode(v,age,1.)
                    diagnostic.append((fine,grouped))
                origin[v][pair]+=1
                if age+26>=THRESH[v]:
                    truth[v]+=retained*((1-restart)**2 if v=='PER_uninterrupted' else 1)
        # Fractional expected masses. Only carry-in search can already be long
        # on arrival; newly jobless entrants here have previous work.
        for step in (1,2):
            arrivals=N*rng.uniform(.08,.22)*extra*carry
            for v in ('COL_search','MEX_groups','CHL_month','PER_uninterrupted'):
                truth[v]+=arrivals*(previous_workers/N if v.startswith('COL_') else 1)*((qbase*(1-restart if v=='PER_uninterrupted' else 1)) if step==1 else 1)
    check=[]
    for h in (1,2):
        counts=[eligible([(a,b,1) for a,b in vals],53,h) for vals in zip(*diagnostic)]
        check.append(100*(counts[1][1]-counts[1][0]-counts[0][1]+counts[0][0])/len(diagnostic))
    return dict(coarsening=check,origin={v:[(lo,hi,n) for (lo,hi),n in sorted(counts.items())] for v,counts in origin.items()},
                truth={v:truth[v]*100/sum(origin[v].values()) for v in VIEWS},masks={**{g:t for g,(t,_) in mask_id.items()},**{v:a[0] for v,a in rates.items()}})


def predict(obs,v):
    a,b=eligible(obs,THRESH[v],2); scale=100/sum(x[2] for x in obs)
    a,b=a*scale,b*scale
    l=.55*(.86 if v=='PER_uninterrupted' else 1)
    e=0 if v in (*BALKANS,'COL_min') else 100*.22*.20
    raw=bounds(a,b,l,.85,e)
    acc=bounds(a,b,0,1,e)
    q=(l+.85)/2
    # Same data and dynamic limits; midpoint assumptions, not an oracle.
    mid=(a+b)/2*q*q+(e/2)*(1+q)
    return dict(reach=raw,accounting=acc,survival=(mid,mid)),(a,b,l,.85,e)


def savecsv(path,fields,rows):
    with path.open('x') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(fields);w.writerows(rows)


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    # One source of randomness per family; all views on the same people.
    rng=random.Random(382063); errors=defaultdict(list)
    for _ in range(96):
        panel=simulated(rng.getrandbits(62),True)
        for v in VIEWS:
            y=panel['truth'][v]
            for k,(lo,hi) in predict(panel['origin'][v],v)[0].items():
                errors[v,k].append(max(lo-y,y-hi))
    offset={key:sorted(z)[math.ceil(.9*(len(z)+1))-1] for key,z in errors.items()}
    receipt=dict(calibration_seed=382063,test_seed=382099,n_calibration=96,n_test=192,
                 offsets={v:{k:offset[v,k] for k in METHODS} for v in VIEWS},
                 sha256={str(p.name):sha(p) for p in [ROOT/'reach.py',ROOT/'DESIGN.md',EU]})
    for cc in ('mexico','chile'):
        receipt['sha256'][cc+'.csv']=sha(ROOT.parent/'pacific'/cc/'observed.csv')
    (out/'lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
    rng=random.Random(382099)
    predictions=[]; observations=[]; targets={}; lp_error=0; coarsen=[]
    for i in range(192):
        seed=rng.getrandbits(62)
        for scenario,carry,stress in [('carry',True,False),('no_carry',False,False),('shift',True,True)]:
            family=simulated(seed,carry,stress)
            if scenario=='carry': coarsen.append([i,*family['coarsening']])
            for v in VIEWS:
                obs=family['origin'][v]; y=family['truth'][v]
                targets[i,scenario,v]=y
                # Lossless sparse histogram, weights are raw counts across 3 snapshots.
                observations.append([i,scenario,v,family['masks'].get(v,''),json.dumps(obs,separators=(',',':'))])
                raw,args=predict(obs,v)
                if i in (0,47,95,143,191) and scenario=='carry':
                    lp=linear_program(*args)
                    lp_error=max(lp_error,max(abs(x-z) for x,z in zip(lp,raw['reach'])))
                for k,(lo,hi) in raw.items():
                    t=offset[v,k]; cen=(lo+hi)/2; cl=max(0,min(lo-t,cen)); ch=max(hi+t,cen)
                    predictions.append([i,scenario,v,k,lo,hi,cl,ch])
    savecsv(out/'toyset.csv',('family','scenario','view','source_mask_quarter','age_interval_histogram'),observations)
    savecsv(out/'predictions.csv',('family','scenario','view','method','lo','hi','cal_lo','cal_hi'),predictions)
    (out/'prediction-lock.json').write_text(json.dumps({p:sha(out/p) for p in ['predictions.csv','toyset.csv','lock.json']},indent=2)+'\n')
    savecsv(out/'scoring-truth.csv',('family','scenario','view','long_mass_per_100_initial'),[(*ix,y) for ix,y in targets.items()])
    groups=defaultdict(list)
    for i,s,v,k,lo,hi,cl,ch in predictions:
        y=targets[i,s,v]
        groups[s,v,k].append([float(lo-1e-9<=y<=hi+1e-9),hi-lo,float(cl-1e-9<=y<=ch+1e-9),ch-cl])
    scores={ix:list(map(statistics.mean,zip(*vs))) for ix,vs in groups.items()}
    savecsv(out/'scores.csv',['scenario','view','method','raw_coverage','raw_width','cal_coverage','cal_width'],
            [(*ix,*s) for ix,s in scores.items()])
    gap={s:statistics.mean(targets[i,s,'COL_search']-targets[i,s,'COL_min'] for i in range(192))
         for s in ['carry','no_carry','shift']}
    fails=[v for v in VIEWS if not (scores['carry',v,'reach'][2]>=max(.85,scores['carry',v,'survival'][2]-.03)
         and scores['carry',v,'reach'][3]<min(scores['carry',v,k][3] for k in ['accounting','survival']))]
    savecsv(out/'grouping-contrast.csv',['family','additional_ambiguous_mass_h13','additional_ambiguous_mass_h26'],coarsen)
    d13=statistics.mean(row[1] for row in coarsen); d26=statistics.mean(row[2] for row in coarsen)
    digest=dict(lp_error=lp_error,clock_delta=gap,grouping_only_ambiguity_per100=dict(weeks13=d13,weeks26=d26),HD4=d13>0 and d26==0,
                HD1=lp_error<1e-4 and all(scores[s,v,'reach'][0]==1 and scores[s,v,'reach'][1]<scores[s,v,'accounting'][1] for v in VIEWS for s in ('carry','no_carry')),
                HD2=not fails,HD2_failing_views=fails,HD3=gap['carry']>1 and abs(gap['no_carry'])<1e-9)
    (out/'verdict.json').write_text(json.dumps(digest,indent=2)+'\n')
    print(json.dumps(digest))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',required=True,type=Path,help='fresh output directory')
    run(cli.parse_args().output)
