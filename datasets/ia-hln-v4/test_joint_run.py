import unittest
import numpy as np
import torch as t

from experiment import evaluate, prepare, fit, verify, refine_batch


class Run(unittest.TestCase):
    def test_training_and_frozen_full_reencoding(self):
        t.set_default_dtype(t.float64)
        t.set_num_threads(1)
        parts, band, beta = prepare()
        tr,val = parts['train'],parts['val']
        net, _ = fit(tr,val,'gru','joint',801,epochs=1)
        d = parts['later']
        score = evaluate(net,d)
        self.assertEqual(len(score['mae']),59*28)
        self.assertTrue(np.isfinite(score['mae']).all())
        self.assertFalse(score['flip'][d['inside'].numpy()].any())
        refined = refine_batch(d)
        self.assertTrue(len(refined['index'])>0)
        self.assertEqual(verify(net,d,refined),0)
        altered = dict(d,truth=-d['truth'],y=d['y']*0)
        net.eval()
        with t.no_grad():
            orig = net(d)
            changed = net(altered)
            for a,b in zip(orig,changed):
                t.testing.assert_close(a,b)

    def test_zero_is_a_retraction_and_not_a_flip(self):
        from experiment import reversals
        delta = t.tensor([-2.,1.,1.,0.,1.])
        truth = t.tensor([2.,0.,-.4,2.,1.])
        flips, erased = reversals(delta,truth)
        self.assertEqual(flips.tolist(),[True,False,True,False,False])
        self.assertEqual(erased.tolist(),[False,True,False,False,False])
