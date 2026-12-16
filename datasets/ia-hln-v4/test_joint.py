import unittest

import numpy as np
import torch as t

import bottleneck
import joint as j


class Joint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t.set_num_threads(1)
        t.set_default_dtype(t.float64)
        cls.a, cls.p = j.releases.load()
        cls.keys = j.releases.windows(cls.a, cls.p)
        cls.band = j.calibrate(cls.a)

    def test_no_post_cutoff_calibration(self):
        before = {k:v for k,v in self.a.items() if k[1]<4*2015}
        np.testing.assert_allclose(j.calibrate(before), self.band)
        self.assertEqual(len(self.band),3)

    def test_refinement_reencodes_same_mechanism(self):
        keys = self.keys['test'][:18]
        left = j.data(self.a,self.p,keys,'partial',self.band)
        full = j.data(self.a,self.p,keys,'full',self.band)
        subset = left['inside']
        self.assertTrue(subset.any())
        for enc in ('gru','attention'):
            for arm in j.CFG['arms']:
                net = j.Head(enc,arm)
                low,high = net(left)
                fl,fh = net(full)
                t.testing.assert_close(fl,fh)
                actual = fl.repeat_interleave(28)
                self.assertTrue((low[subset]<=actual[subset]+1e-9).all())
                self.assertTrue((high[subset]>=actual[subset]-1e-9).all())
                (low+high).mean().backward()
                self.assertTrue(all(t.isfinite(p.grad).all() for p in net.parameters()
                                    if p.grad is not None))

    def test_aggregate_contrast_is_not_a_cycle(self):
        f = np.array([[[8,4,0],[1,2,0],[1,1,3]]],float)
        self.assertNotEqual(j.signed_sum(f)[0],0.)
        self.assertEqual(bottleneck.current(f)[0],0.)

    def test_equal_fit_unequal_response_under_same_margins(self):
        f = np.full((1,3,3), 100.)
        rev = f + 5*j.RING
        for axis in (1,2):
            np.testing.assert_array_equal(f.sum(axis),rev.sum(axis))
        k = t.tensor(bottleneck.current(rev))
        params = (t.tensor([[1.,0.]]),t.zeros(1,2),t.tensor([[0.,1.]]),
                  t.zeros(1,2), t.zeros(1))
        def score(x,g):
            return j.cayley.response(x,*params,t.tensor([g]))
        zero = t.zeros(1)
        t.testing.assert_close(score(zero,1.),score(zero,2.))
        self.assertFalse(t.allclose(score(k,1.),score(k,2.)))

    def test_tight_release_separates_equal_fit_worst_losses(self):
        shown = np.full((1,3,3),100.)
        shown[0][j.RING==1] = np.nan
        a,b,ok = bottleneck.interval(shown,np.full((1,3),295.),np.full((1,3),305.),
                                      np.array([[885.,915.]]))
        self.assertTrue(ok[0])
        np.testing.assert_allclose([a[0],b[0]],[-500/885,500/915])
        args = (t.tensor([[1.,0.]]),t.zeros(1,2),t.tensor([[0.,1.]]),
                t.zeros(1,2),t.zeros(1))
        worst = []
        for gain in (1.,2.):
            params = (*args,t.tensor([gain]))
            self.assertEqual(float(j.cayley.response(t.zeros(1),*params)),0.)
            ends = j.cayley.envelope(t.tensor(a),t.tensor(b),*params)
            worst.append(max(float(x.square()) for x in ends))
        self.assertGreater(worst[1],worst[0])
