import unittest

import numpy as np
import torch as t
import releases
from model_v3 import Model, inputs, anchor, loss, examples, bank


class ReleaseAware(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        t.set_default_dtype(t.float64)
        t.set_num_threads(1)
        cls.clean, cls.partial = releases.load()
        cls.keys = releases.windows(cls.clean, cls.partial)['test'][:4]
        cls.h, cls.v, cls.y = examples(cls.clean, cls.partial, cls.keys)
        cls.masks = bank(cls.partial)

    def test_unavailable_is_not_an_observed_zero(self):
        self.assertEqual(self.masks.shape, (28, 3, 3))
        a = self.v.copy()
        a[0, 0, 1] = np.nan
        b = a.copy()
        b[0, 0, 1] = 0.
        self.assertFalse(t.equal(inputs(self.h,a)['x'], inputs(self.h,b)['x']))
        c, q = self.keys[-1]
        changed = dict(self.clean)
        changed[c,q] = np.ones((3, 3))
        h, v, y = examples(changed, self.partial, self.keys)
        np.testing.assert_array_equal(h, self.h)
        np.testing.assert_array_equal(v, self.v)
        self.assertFalse(t.equal(y, self.y))

    def test_mixed_and_gradient(self):
        h = np.repeat(self.h[:1], 4, axis=0)
        v = np.repeat(self.v[:1], 4, axis=0)
        v[1, 0, 1] = np.nan
        v[2] = np.nan
        v[3, 0, 1] = np.nan
        v[3, 1, 2] = 2*h[3,-1].sum()
        d = inputs(h, v)
        d['base'] = anchor(d, self.y)
        for enc in ('gru','attention'):
            net = Model(enc, 'v3')
            o = net(d)
            self.assertTrue(o['feasible'][0])
            self.assertTrue(o['feasible'][1])
            self.assertFalse(o['feasible'][3])
            self.assertFalse(o['active'][2:].any())
            self.assertEqual(float(o['effect'][2:].detach().abs().sum()), 0.)
            t.testing.assert_close(o['pred'][3], d['base'][3])
            t.testing.assert_close(o['lo'][0], o['hi'][0])
            t.testing.assert_close(o['pred'][:,1],o['pred'][:,0]*(1-o['pred'][:,2]/100))
            self.assertLessEqual(float((o['lo']-o['hi']).detach().max()), 1e-10)
            loss(o,self.y,'v3').backward()
            self.assertTrue(t.isfinite(net.generator.grad).all())
            self.assertGreater(net.port.weight.grad.abs().sum().item(),0)

    def test_observed_and_inferred(self):
        mask = self.v.copy()
        mask[:, 0, 1] = np.nan
        d = inputs(self.h, mask)
        d['base'] = anchor(d, self.y)
        net = Model('gru', 'v3')
        out = net(d)
        truth = t.tensor(self.v)
        inside = ((truth.sum(2) >= d['lower']) & (truth.sum(2) <= d['upper'])).all(1)
        inside &= (truth.sum((1,2)) >= d['totals'][:,0]) & (truth.sum((1,2)) <= d['totals'][:,1])
        self.assertTrue(inside.any())
        latent = out['w'][:,0,1]*(truth[:,0,1]-d['previous'][:,0,1])
        shift = ((truth-d['previous'])*out['w']).sum((1,2))
        t.testing.assert_close((out['observed']+latent)[inside], shift[inside])
        self.assertTrue((shift[inside] >= out['lo'][inside]-1e-10).all())
        self.assertTrue((shift[inside] <= out['hi'][inside]+1e-10).all())

    def test_conditioned_storage(self):
        d = inputs(self.h, np.full_like(self.v, np.nan))
        net = Model('gru','v3')
        a, inv = net.dynamics_for(d)
        j, r, _, _ = net.dynamics()
        z, u = t.randn(2, len(self.h), 4, 1)
        nxt = a @ z + inv @ u
        mid = (nxt+z)/2
        t.testing.assert_close((nxt.square()-z.square()).sum(1)/2,
                               (mid*(u-(r+t.eye(4))@mid)).sum(1))
