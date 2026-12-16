import unittest
import numpy as np
import windows
import runner


class RunTests(unittest.TestCase):
    def test_no_negative_or_renormalized_forecasts(self):
        test=windows.load("Q")["test"]
        p=test['y'].copy()
        p[0,0,0]+=0.01
        with self.assertRaises(ValueError):
            runner.evaluate('last_100',0,test,p)
        p[0,0]=[1.1,-.1,0]
        with self.assertRaises(ValueError):
            runner.evaluate('last_100',0,test,p)

    def test_targets_and_linked_rate(self):
        z=windows.load('M')['test']
        rows=runner.evaluate('last_100',0,z,z['x'][:,-1])
        self.assertEqual(len(rows),97)
        for i,r in enumerate(rows):
            self.assertEqual((r['country'],r['period']),z['keys'][i])
            self.assertAlmostEqual(r['matrix_mae_pp'],100*np.mean(abs(z['x'][i,-1]-z['y'][i])))
            y=z['prev'][i]@z['x'][i,-1]
            self.assertAlmostEqual(r['u_hat'],100*y[1]/(y[0]+y[1]))
            self.assertAlmostEqual(r['EU'],z['x'][i,-1,0,1])

    def test_release(self):
        for freq,n in [('Q',280),('M',97)]:
            root=runner.ROOT/'Results'/freq
            scores=runner.read(root/'predictions.csv.gz')
            log=runner.read(root/'epochs.csv.gz')
            self.assertEqual(len(scores), n*(7+15*5))
            self.assertEqual(len(log),45*40)
            self.assertEqual(sum(r['selected']=='True' for r in log),45)
            self.assertEqual(len({(r['country'],r['period'],r['method'],r['seed']) for r in scores}),len(scores))
            self.assertLess(max(float(r['row_error']) for r in scores),1e-9)
            self.assertLess(max(float(r['anchor_error']) for r in scores if r['method'].startswith('ph_')),1e-9)
            self.assertLess(max(float(r['kappa']) for r in scores if r['method'].endswith('_0')),1e-8)
