import unittest
from pathlib import Path
import csv
import numpy as np
import study


class Evidence(unittest.TestCase):
    def test_guarded_comparison(self):
        y=np.asarray([1.,2.,3.,4.,5.,6.,7.,8.])
        same=study.paired(y+.015,y,1)
        self.assertAlmostEqual(same['upper95_pp'],.015)
        self.assertTrue(same['screen_absolute'])
        self.assertFalse(study.paired(y+.022,y,1)['screen_absolute'])

    def test_observations(self):
        with (study.ROOT/'RateResults'/'scores.csv').open() as f:
            rows=list(csv.DictReader(f))
        for h,targets in [('1',152),('4',95)]:
            d={r['method']:r for r in rows if r['h']==h}
            self.assertTrue({'free','post','soft','exact','energy','isotropic','permuted',
                             'vacancy','vacancy_mask','masks','protected','guarded','B1','B2','B3'}<=d.keys())
            for m in ['exact','post','energy','protected','guarded']:
                self.assertEqual(float(d[m]['incoherent_pct']),0)
                self.assertEqual(int(d[m]['targets']),targets)
            self.assertEqual(float(d['protected']['mae_u']),float(d['B2' if h=='1' else 'B3']['mae_u']))
            for m in ['guarded','guarded_isotropic','guarded_permuted','guarded_free']:
                self.assertLessEqual(float(d[m]['max_move_pp']),.015000001)

    def test_country_id_separate_from_explanation(self):
        test=dict(keys=[('COL',8103)],b=np.array([[60.,54.,10.]]))
        pieces=np.zeros((1,len(study.GROUPS),3))
        pieces[0,study.GROUPS.index('country'),2]=.01
        [row]=study.diagnostics(1,test,801,'energy',test['b']+[0,0,.01],pieces)
        self.assertEqual(row['country'],'COL')
        self.assertAlmostEqual(row['contribution_country'],.01)

    def test_export_and_reconstruction(self):
        import hashlib
        import json
        out=study.ROOT/'RateResults'
        meta=json.loads((out/'run.json').read_text())
        for filename, expected in meta['hashes'].items():
            self.assertEqual(hashlib.sha256((study.ROOT/filename).read_bytes()).hexdigest(),expected)
        with (out/'explanations.csv').open() as f:
            effects=list(csv.DictReader(f))
        with (out/'forecasts.csv').open() as f:
            pred=list(csv.DictReader(f))
        keys={(r['h'],r['country'],r['target'],r['arm'],r['seed']):r for r in pred}
        self.assertEqual(len(keys),len(pred))
        self.assertEqual(len(effects),247*6*5)
        for r in effects:
            name='guarded' if r['arm']=='energy' else 'guarded_'+r['arm']
            row=keys[(r['h'],r['country'],r['target'],name,r['seed'])]
            self.assertAlmostEqual(float(row['u_hat']),float(r['guarded']))
            self.assertAlmostEqual(float(row['u_hat']),float(r['reference'])+
                                   sum(float(r['contribution_'+g]) for g in study.GROUPS))
            self.assertLess(abs(float(row['gap'])),1e-9)
