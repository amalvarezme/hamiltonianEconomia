"""Post-hoc diagnostics: how many statistical forecasts could one uniformly protect?"""
from collections import defaultdict
import csv
from statistics import mean

from rates import ROOT, CFG, pilot


def radius(anchors):
    a,b=min(anchors),max(anchors)
    return (a+b)/2,(b-a)/2


def audit():
    d=defaultdict(dict)
    with (ROOT/'RateResults/forecasts.csv').open() as f:
        for r in csv.DictReader(f):
            if r['arm'] in ['B1','B2','B3']:
                d[int(r['h']),r['country'],r['target']][r['arm']]=float(r['u_hat'])
    out=[]
    for h,expected in [(1,152),(4,95)]:
        rows={k:v for k,v in d.items() if k[0]==h}
        if len(rows)!=expected or any(set(row)!={'B1','B2','B3'} for row in rows.values()):
            raise ValueError('Missing matched benchmark')
        for c in ['ALL',*sorted({k[1] for k in rows})]:
            sub=[v for k,v in rows.items() if c=='ALL' or k[1]==c]
            gap=mean(abs(v['B2']-v['B3']) for v in sub)
            for methods in [('B2','B3'),('B1','B2','B3')]:
                values=[radius([v[m] for m in methods])[1] for v in sub]
                out.append(dict(h=h,country=c,methods='+'.join(methods),dates=len(values),
                                feasible=sum(r<CFG['absolute_margin_pp'] for r in values),
                                mean_minimax_radius_pp=mean(values),B2_B3_mean_gap_pp=gap,
                                max_radius_pp=max(values)))
    return out


if __name__=='__main__':
    pilot.save(ROOT/'RateResults/margin.csv',audit())
