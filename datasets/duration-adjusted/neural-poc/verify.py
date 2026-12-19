"""Re-score locked predictions without fitting networks or generating trajectories."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np


def verify(root):
    lock=json.loads((root/'prediction-lock.json').read_text())
    assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==value for name,value in lock.items())
    fit=json.loads((root/'fit-lock.json').read_text())
    assert all(hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest()==value for name,value in fit['source_hashes'].items())
    with (root/'summary.csv').open() as f:
        scores={r['run']:r for r in csv.DictReader(f)}
    with np.load(root/'forecasts.npz',allow_pickle=False) as pred,np.load(root/'truth.npz',allow_pickle=False) as truth:
        assert set(scores)==set(pred) and len(truth.files)==4
        for k,x in pred.items():
            assert x.shape==(200,48,3)
            s,c,g,n,arm=k.split('-');y=truth[s+'-'+c]
            l,m,h=x.transpose(2,0,1)
            assert np.all((0<=l)&(l<=m)&(m<=h))
            a=scores[k]
            for name,v in [('mae',abs(m-y)),('width',h-l),('coverage',(l<=y)&(y<=h)),
                           ('score',h-l+20*(np.maximum(l-y,0)+np.maximum(y-h,0)))]:
                assert abs(v.mean()-float(a[name]))<1e-9,(k,name)
            if arm in ('H','generic','placebo') and float(a['weight'])==0:
                np.testing.assert_array_equal(x,pred[f'{s}-{c}-{g}-{n}-none'])
        print(f'Verified {len(scores)} variants/scenarios, {len(scores)*200*48:,} interval records (not independent).')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('results',type=Path)
    verify(cli.parse_args().results)
