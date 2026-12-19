"""Offline descriptive audits of weighted aggregate duration bins, not person records."""
import argparse
import csv
import re
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

BINS=('lt4w','4_to_12w','13_to_25w','26_to_51w','eq52w','gt52w')
S='search_weeks'
L='min_search_since_job_weeks'
ROOT=Path(__file__).resolve().parent.parent


def mass(x):
    w=D(str(x))
    if not w.is_finite() or w<0: raise ValueError('Invalid aggregate mass')
    return w


def bin_share(total,positive,unknown):
    total,positive,unknown=map(mass,(total,positive,unknown))
    if positive+unknown>total: raise ValueError('Mass exceeds denominator')
    return (100*positive/total,100*(positive+unknown)/total) if total else (None,None)


def geih_gaps(rows):
    cells={}; periods=set()
    for r in rows:
        period,c,p,b=r['period'],r['clock'],r['population'],r['bin']
        flag=str(r['paired_support'])
        if (r['country']!='COL' or r['frequency']!='M' or r['unit']!='weighted_persons' or
            not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',period) or c not in (S,L) or
            p not in ('worked_before','first_search','unknown_history') or flag not in ('0','1')):
            raise ValueError('Expected native monthly GEIH aggregate')
        if flag=='1' and (p!='worked_before' or b not in BINS): raise ValueError('Invalid paired support')
        allowed=(*BINS,'unknown') if c==S or flag=='1' else (('not_applicable',) if p=='first_search' else ('unknown',))
        if b not in allowed: raise ValueError('Inconsistent clock or bin')
        key=(period,p,flag,c,b)
        if key in cells: raise ValueError('Duplicate aggregate')
        cells[key]=mass(r['value']); periods.add(period)
    if not periods: raise ValueError('No observations')
    result=[]
    for period in sorted(periods):
        def amount(p,flag,c,bins):
            return sum((cells.get((period,p,flag,c,b),D(0)) for b in bins),D(0))
        allbins=(*BINS,'unknown','not_applicable')
        for p in ('worked_before','first_search','unknown_history'):
            for flag in ('0','1'):
                if amount(p,flag,S,allbins)!=amount(p,flag,L,allbins): raise ValueError('Clock totals differ')
        wp='worked_before'
        paired=amount(wp,'1',S,allbins)
        denom=paired+amount(wp,'0',S,allbins)
        for idx in range(1,len(BINS)):
            if amount(wp,'1',S,BINS[idx:])<amount(wp,'1',L,BINS[idx:]):
                raise ValueError('Minimum clock exceeds search on paired support')
        for cut,high in [('>=52w',BINS[-2:]),('>52w',BINS[-1:])]:
            delta=amount(wp,'1',S,high)-amount(wp,'1',L,high)
            ambiguous=amount(wp,'0',S,(*high,'unknown'))
            lo,hi=bin_share(denom,delta,ambiguous)
            result.append(dict(period=period,threshold=cut,denominator=denom,paired_mass=paired,
                               first_search_excluded=amount('first_search','0',S,allbins),
                               unknown_history_excluded=amount('unknown_history','0',S,allbins),
                               certain_mass=delta,possible_mass=delta+ambiguous,lower_pp=lo,upper_pp=hi,
                               paired_only_pp=100*delta/paired if paired else None))
    return result


def pacific():
    output=[]
    for name in ('mexico','chile'):
        groups=defaultdict(dict)
        with (ROOT/'pacific'/name/'observed.csv').open() as f:
            for r in csv.DictReader(f):
                g=groups[r['country'],r['period'],r['clock']]
                if r['bin'] in g: raise ValueError('Duplicate source bin')
                g[r['bin']]=mass(r['value'])
        for (country,period,clock),bins in sorted(groups.items()):
            lo,hi=bin_share(bins['total'],bins['gt12m'],bins['unknown'])
            output.append(dict(country=country,period=period,clock=clock,threshold='>12m',
                               denominator=bins['total'],declared_long=bins['gt12m'],unknown=bins['unknown'],
                               lower_pct=lo,upper_pct=hi,width_pp=hi-lo))
    return output


def write(path,rows):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    g=sub.add_parser('geih',help='summarize native monthly geih.py aggregate file, no personal data')
    g.add_argument('aggregate',type=Path)
    for s in [g,sub.add_parser('pacific',help='summarize local official Mexico and Chile bins')]:
        s.add_argument('output',type=Path,help='fresh CSV output')
    args=p.parse_args()
    if args.mode=='geih':
        with args.aggregate.open(encoding='utf-8-sig') as f: rows=geih_gaps(csv.DictReader(f))
    else: rows=pacific()
    write(args.output,rows)
