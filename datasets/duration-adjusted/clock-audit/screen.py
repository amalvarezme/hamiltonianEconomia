"""Fresh synthetic stress of aggregate-only bounds. No real GEIH data."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import sys
from audit import geih_gaps,write

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'colombia'))
from geih import aggregate


def sample(rng):
    rows=[]
    for i in range(400):
        prior=rng.choices(['2','1',''],weights=[86,10,4])[0]
        last=min(240,int(rng.expovariate(1/34)))
        search=max(0,last-rng.randrange(15))+(rng.randrange(10,60) if prior=='2' and rng.random()<.30 else 0)
        rows.append(dict(period='2024-01',person_key=str(i),unemployed='1',age='35',
                         weight=str(rng.randrange(1,5)),P7310=prior,P7250=str(search),
                         P7320=str(last) if prior=='2' else ''))
    return rows


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    files=[HERE/'DESIGN.md',HERE/'audit.py',HERE/'screen.py',HERE.parent/'colombia/geih.py']
    (out/'design-lock.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
    rng=random.Random(6141571); results=[]
    for family in range(128):
        rows=sample(rng)
        known=[i for i,r in enumerate(rows) if r['P7310']=='2']
        weights=sum(int(rows[i]['weight']) for i in known)
        priority={i:rng.random() for i in known}
        patterns={i:rng.choice(('S','L','SL')) for i in known}
        for mode in ('complete','uniform','selective'):
            def order(i):
                crossing=int(rows[i]['P7250'])>=52>int(rows[i]['P7320'])
                return -math.log(max(priority[i],1e-15))/(8 if mode=='selective' and crossing else 1)
            hide=set(sorted(known,key=order)[:len(known)//4]) if mode!='complete' else set()
            masked=[r.copy() for r in rows]
            for i in hide:
                if 'S' in patterns[i]:masked[i]['P7250']=''
                if 'L' in patterns[i]:masked[i]['P7320']=''
            for r in geih_gaps(aggregate(masked)):
                cut=52 if r['threshold']=='>=52w' else 53
                truth=100*sum(int(rows[i]['weight']) for i in known if int(rows[i]['P7250'])>=cut>int(rows[i]['P7320']))/weights
                lo,hi,complete=map(float,[r['lower_pp'],r['upper_pp'],r['paired_only_pp']])
                results.append(dict(family=family,mask=mode,threshold=r['threshold'],truth=truth,
                                    lower=lo,upper=hi,paired_only=complete,masked=len(hide),
                                    covered=lo-1e-10<=truth<=hi+1e-10))
    write(out/'synthetic-only.csv',results)
    report=[]
    for mode in ('complete','uniform','selective'):
        for cut in ('>=52w','>52w'):
            rr=[r for r in results if r['threshold']==cut and r['mask']==mode]
            report.append(dict(mask=mode,threshold=cut,families=len(rr),covered=sum(r['covered'] for r in rr),
                               mean_width_pp=statistics.mean(r['upper']-r['lower'] for r in rr),
                               paired_only_bias_pp=statistics.mean(r['paired_only']-r['truth'] for r in rr)))
    write(out/'scores.csv',report)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);run(p.parse_args().output)
