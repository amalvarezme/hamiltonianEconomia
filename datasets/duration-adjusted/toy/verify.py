"""Independent readback of the release's forecasts, target alignment and file locks."""
import csv
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def verify(root):
    root=Path(root); here=Path(__file__).resolve().parent
    def rows(file):
        with (root/file).open() as f: return list(csv.DictReader(f))
    def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
    pre=json.loads((root/'lock.json').read_text())
    for key,p in [('DESIGN.md',here/'DESIGN.md'),('reach.py',here/'reach.py'),
                  ('observations.csv',here.parent/'europe/observed/observations.csv'),('mexico.csv',here.parent/'pacific/mexico/observed.csv'),('chile.csv',here.parent/'pacific/chile/observed.csv')]:
        assert pre['sha256'][key]==h(p)
    assert all(h(root/name)==digest for name,digest in json.loads((root/'prediction-lock.json').read_text()).items())
    key=lambda r:(r['family'],r['scenario'],r['view'])
    obs={key(r):r for r in rows('toyset.csv')}
    truth={key(r):float(r['long_mass_per_100_initial']) for r in rows('scoring-truth.csv')}
    assert set(obs)==set(truth) and len(truth)==192*3*9
    groups=defaultdict(list);keys=set()
    for r in rows('predictions.csv'):
        k=key(r); method=r['method']; assert (*k,method) not in keys
        keys.add((*k,method));y=truth[k]
        lo,hi,cl,ch=map(float,[r['lo'],r['hi'],r['cal_lo'],r['cal_hi']])
        assert 0<=lo<=hi and 0<=cl<=ch
        if method=='reach':
            intervals=json.loads(obs[k]['age_interval_histogram'])
            cut=57 if k[-1]=='CHL_month' else 53 if k[-1] in ('MEX_groups','PER_uninterrupted') else 52
            low=sum(n for a,b,n in intervals if a+26>=cut)
            high=sum(n for a,b,n in intervals if b+26>=cut)
            n0=sum(n for a,b,n in intervals)
            retention=.55*(.86 if k[-1]=='PER_uninterrupted' else 1)
            added=4.4*(1+.85) if k[-1] in ('COL_search','MEX_groups','CHL_month','PER_uninterrupted') else 0.
            assert abs(lo-100*low/n0*retention**2)<1e-9 and abs(hi-100*high/n0*.85**2-added)<1e-9
        groups[k[1],k[2],method].append((lo-1e-9<=y<=hi+1e-9,hi-lo,cl-1e-9<=y<=ch+1e-9,ch-cl))
    assert len(keys)==len(obs)*3 and len(groups)==81
    for r in rows('scores.csv'):
        got=list(map(statistics.mean,zip(*groups[r['scenario'],r['view'],r['method']])))
        assert all(abs(x-float(r[k]))<1e-9 for x,k in zip(got,['raw_coverage','raw_width','cal_coverage','cal_width']))
    print(f'{len(obs)} origin summaries, {len(keys)} forecast intervals, {len(groups)} scores independently checked')


if __name__=='__main__': verify(sys.argv[1])
