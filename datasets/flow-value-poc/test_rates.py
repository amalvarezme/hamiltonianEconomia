import unittest

import numpy as np
import torch
import rates as r


class RateChecks(unittest.TestCase):
    def test_protected_reconciliation(self):
        original = np.array([[60.,53.,14.],[55.,48.,3.],[52.,37.,8.]])
        anchor = np.array([12.,6.,8.])
        fixed = r.close(original,anchor)
        np.testing.assert_array_equal(fixed[:,2],anchor)
        np.testing.assert_allclose(fixed[:,1], fixed[:,0]*(1-anchor/100))
        z = r.protect(original,anchor)
        np.testing.assert_allclose(z[:,2],[12.015,5.985,8.])
        for value in [0.,4.,7.,26.,100.]:
            self.assertLessEqual(max(abs(value-z[:,2])-abs(value-anchor)),.015000001)

    def test_energy_is_not_isotropic_and_has_no_response_at_reference(self):
        b = torch.tensor([[60.,54.,10.]],dtype=torch.float64)
        y = torch.tensor([[60.,53.4,11.]],dtype=torch.float64)
        self.assertEqual(r.storage(b,b,'energy').item(),0)
        self.assertGreater(r.storage(y,b,'energy').item(),r.storage(y,b,'isotropic').item())
        self.assertNotEqual(r.storage(y,b,'permuted').item(),r.storage(y,b,'energy').item())

    def test_anchors_and_dates(self):
        sets=r.prepare(1)
        self.assertEqual([len(s['keys']) for s in sets],[1075,118,152])
        self.assertEqual(set(c for c,t in sets[2]['keys']),set(r.panel.SURVEYS))
        self.assertNotIn('COL',[c for c,t in sets[1]['keys']])
        np.testing.assert_allclose(sets[2]['b'][:,2],sets[2]['controls']['B2'],atol=1e-10)
        self.assertTrue(np.isfinite(sets[0]['x']).all())

    def test_interpretable_correction_and_control(self):
        base=np.array([[63.,56.7,10.]])
        terms=np.zeros((1,len(r.GROUPS),3))
        terms[0,-2,2]=.20
        terms[0,3,2]=-.05
        parts=r.explain(base,terms,.015)
        self.assertAlmostEqual(parts.sum(),.015)
        self.assertGreater(parts[0,-2],0)
        self.assertLess(parts[0,3],0)
        self.assertEqual(parts[0,-1],0)
        self.assertTrue(np.isfinite(r.explain(base,terms*0,.015)).all())

    def test_frozen_checkpoint_and_unlabelled_test(self):
        train,val,test = r.prepare(4)
        self.assertEqual([len(s['keys']) for s in [train,val,test]],[982,67,95])
        blind = {k:test[k] for k in ('x','b')}
        for arm in r.CFG['variants']:
            pred,terms,log=r.fit(train,val,blind,801,arm,3)
            self.assertEqual(sum(i['selected'] for i in log),1)
            self.assertTrue(min(log,key=lambda i:i['val_loss'])['selected'])
            self.assertTrue(np.isfinite(pred).all())
            if arm not in ('free','soft'):
                np.testing.assert_allclose(pred[:,1],pred[:,0]*(1-pred[:,2]/100))
            expected=r.explain(test['b'],terms,.015).sum(1)
            np.testing.assert_allclose(expected,r.protect(pred,test['b'][:,2])[:,2]-test['b'][:,2],atol=1e-10)
            if arm=='masks':
                np.testing.assert_allclose(terms[:,6:],0)
            if arm!='vacancy':
                np.testing.assert_allclose(terms[:,-1],0)
