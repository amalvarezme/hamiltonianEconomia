"""Descriptive observation support at a six-month horizon; never treats a bin as a time series origin."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'observed/observations.csv'
COUNTRIES=('COL','MEX','CHL','PER','MKD','SRB','MNE','BIH','ALB')
EU={'MKD','SRB','MNE','BIH'}
LONG={'M12-17','M18-23','M24-47','M_GE48'}


def windows(inputs,targets,breaks,L,H):
    origins=[]
    for t in sorted(inputs):
        start,end=t-L+1,t+H
        if (all(k in inputs for k in range(start,t+1)) and end in targets
                and all(k in inputs|targets for k in range(start,end+1))
                and not any(start<b<=end for b in breaks)):
            origins.append(t)
    # Greedy selection by ending time: entire input-to-outcome blocks do not overlap.
    disjoint=[]
    for t in origins:
        if not disjoint or t-L+1>disjoint[-1]+H: disjoint.append(t)
    return origins,disjoint


def inventory():
    bins=defaultdict(lambda:defaultdict(dict)); breaks=defaultdict(set)
    with DATA.open() as f:
        for r in csv.DictReader(f):
            g=r['country']; freq=r['frequency']
            if freq not in ('Q','M') or r['value']=='':continue
            if g=='CHL' and r['clock']!='search_months_known_dates': continue
            y,s=r['period'].split('-')
            t=int(y)*(4 if freq=='Q' else 12)+int(s.lstrip('Q'))-1
            bins[g][t][r['bin']]=r['quality']
            if 'b' in r['quality'] and g in EU and r['quality'] in ('b','bu','bd','bdu'):breaks[g].add(t)
    for g in COUNTRIES:
        monthly=g=='MEX'
        L,H=(3,6) if monthly else (1,2)
        if g in EU: x={'TOTAL','M6-11'}|LONG;target={'TOTAL'}|LONG
        elif g=='MEX':x={'total','gt6_le12m','gt12m','unknown'};target={'total','gt12m','unknown'}
        elif g=='CHL':x={'total','6_11m','exactly12m','gt12m','unknown'};target={'total','gt12m','unknown'}
        else:x=target={'OUTCOME_NOT_SUPPORTED'}
        inputs={t for t,bb in bins[g].items() if x<=bb.keys()}
        targets={t for t,bb in bins[g].items() if target<=bb.keys()}
        a,b=windows(inputs,targets,breaks[g],L,H)
        yield dict(country=g,frequency=('M' if monthly else 'Q'),lookback=L,horizon=H,
                   usable_origin_periods=len(inputs),candidate_forecasts=len(a),disjoint_full_blocks=len(b))


if __name__=='__main__':
    rows=list(inventory());w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
