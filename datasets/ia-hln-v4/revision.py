"""Post-hoc release-to-full sign stability at equal numbers of declarations."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent/'ia-hln-v3'/'Results'
EPS = 1e-9


def compare(a, b):
    candidates = [[(x,y) for x,y in rows if abs(x)>EPS] for rows in (a,b)]
    k = min(map(len,candidates))
    result = dict(quota=k)
    for label,pool in zip(('old','new'),candidates):
        chosen = sorted(pool,key=lambda z:-abs(z[0]))[:k]
        result[label+'_issued'] = len(pool)
        result[label+'_flip'] = sum(abs(y)>EPS and x*y<0 for x,y in chosen)
        result[label+'_erased'] = sum(abs(y)<=EPS for x,y in chosen)
    return result


def values(path, arm):
    with gzip.open(path,'rt') as f:
        for r in csv.DictReader(f):
            if r['arm']==arm:
                yield (r['encoder'],r['seed'],r['country'],r['target']),r


def audit(split):
    group = defaultdict(lambda: ([],[]))
    series = [dict(values(folder/(split+'_full.csv.gz'),arm))
              for folder,arm in ((OLD,'v3'),(ROOT/'Results','joint'))]
    v3 = values(OLD/(split+'_partial.csv.gz'),'v3')
    v4 = values(ROOT/'Results'/(split+'.csv.gz'),'joint')
    for (k,left),(key,right) in zip(v3,v4,strict=True):
        if k!=key or int(left['replica'])+1 != int(right['mask']):
            raise ValueError('Unpaired origin')
        for field in ('actual','ols'):
            if abs(float(left[field])-float(right[field]))>1e-7:
                raise ValueError('Unmatched target or anchor')
        for j,(row,field) in enumerate(((left,'shift'),(right,'change'))):
            # Do not substitute truth_shift: it never re-encodes the release.
            partial = float(row[field] or 0.)
            full = float(series[j][k][field])
            group[k[:2]][j].append((partial,full))
    for (encoder,seed), (a,b) in group.items():
        yield dict(split=split,encoder=encoder,seed=seed,n=len(a),**compare(a,b))


def outer(shown, box):
    """Loose baseline: optimize each net edge and divide by independent total bounds."""
    import numpy as np
    import torch as t
    from joint import v3
    lower,upper = [], []
    for i in range(3):
        w = np.zeros_like(shown)
        w[:,i,(i+1)%3] = 1
        w[:,(i+1)%3,i] = -1
        a,b,_ = v3.support(*map(t.tensor,[w,shown,*box]))
        lower.append(a.numpy())
        upper.append(b.numpy())
    def ratio(net):
        k = np.maximum(0,np.min(net,0))+np.minimum(0,np.max(net,0))
        return 100*k[:,None]/box[2]
    return ratio(upper).max(1)-ratio(lower).min(1)


def widths():
    import torch as t
    from experiment import prepare
    t.set_num_threads(1)
    t.set_default_dtype(t.float64)
    parts,_,_ = prepare()
    for split in ('test','later','natural'):
        d = parts[split]
        ok = d['valid'].numpy()
        loose = outer(d['shown'],d['box'])[ok]
        sharp = (d['hi']-d['lo']).numpy()[ok]
        if (loose < sharp-EPS).any():
            raise ValueError('Independent bound failed')
        yield dict(split=split,valid=len(loose),strictly_tighter=int((loose>sharp+EPS).sum()),
                   outer=loose.mean(),sharp=sharp.mean())


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--widths',action='store_true',help='compare independent and sharp ranges')
    rows = list(widths()) if parser.parse_args().widths else [
        r for name in ('test','later') for r in audit(name)]
    writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
