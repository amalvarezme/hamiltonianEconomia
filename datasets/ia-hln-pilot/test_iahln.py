import itertools
import unittest

import torch as t

from iahln import IAHLN, decode, objective, support


class Architecture(unittest.TestCase):
    def setUp(self):
        t.manual_seed(42)
        t.set_num_threads(1)
        t.set_default_dtype(t.float64)
        self.x = t.randn(5, 8, 9)
        self.base = t.tensor([[60., 54., 10.]]).repeat(5, 1)

    def test_no_sign_leak_and_gradient(self):
        for encoder in ('gru', 'attention'):
            net = IAHLN(9, encoder, 'ph')
            b, w = net(self.x, self.base)
            self.assertEqual(tuple(w.shape), (5, 4))
            signs = t.ones_like(w)
            loss = objective(b, w, signs, self.base, 'ph', .25)
            loss.mean().backward()
            for module in (net.encoder, net.port, net.observable):
                self.assertTrue(any(p.grad.abs().sum() > 0 for p in module.parameters()))
            self.assertTrue(t.isfinite(net.generator.grad).all())
            self.assertGreater(float(net.generator.grad.abs().sum()), 0)
            result = decode(b, w @ signs[0], 'ph')
            p, e, u = result.unbind(-1)
            t.testing.assert_close(e, p * (1 - u / 100))

    def test_discrete_storage_and_readout(self):
        net = IAHLN(9, 'attention', 'ph')
        b, w = net(self.x, self.base)
        j, r, a, inv = net.dynamics()
        h = net.encode(self.x)
        forces = net.observable(h) * .1
        state = t.zeros(5, 4)
        for u in forces.unbind(1):
            nxt = state @ a.T + u @ inv.T
            z = (nxt + state) / 2
            change = ((nxt.square() - state.square()) / 2).sum(1)
            t.testing.assert_close(change, ((u - z @ r.T) * z).sum(1))
            state = nxt
        t.testing.assert_close(b, self.base + state[:, :3])
        t.testing.assert_close(j, -j.T)
        self.assertTrue((r.diag() > 0).all())
        for s in itertools.product((-1., 1.), repeat=4):
            z = t.zeros_like(state)
            for g, sign in zip(net.port(h[:, -4:]).unbind(1), s):
                z = z @ a.T + .1 * sign * g @ inv.T
            t.testing.assert_close(z[:, 2], w @ t.tensor(s))

    def test_support_and_abstention(self):
        weights = t.randn(5, 4)
        signs = t.tensor([1., -1., 1., -1.]).expand_as(weights)
        known = t.tensor([1., 0., 0., 1.]).expand_as(weights)
        lo, hi, safe = support(weights, signs, known)
        corners = t.tensor(list(itertools.product((-1., 1.), repeat=4)))
        values = (weights * (1 - known)) @ corners.T + (weights * known * signs).sum(1, True)
        t.testing.assert_close(lo, values.min(1).values)
        t.testing.assert_close(hi, values.max(1).values)
        t.testing.assert_close(safe, lo.relu() - (-hi).relu())
        t.testing.assert_close(support(weights, signs, 0.)[2], t.zeros(5))

    def test_equal_fit_distinct_robust_loss(self):
        w = t.zeros(5, 4)
        z = t.ones_like(w)
        # Two mechanisms fit perfectly; only one needs a specific flow orientation.
        alt = w.clone()
        alt[:, :2] = t.tensor([.1, -.1])
        for candidate in (w, alt):
            t.testing.assert_close(objective(self.base, candidate, z, self.base, 'ph', 0.), t.zeros(5))
        self.assertTrue((objective(self.base, alt, z, self.base, 'ph', .25) > 0).all())
        t.testing.assert_close(objective(self.base, w, z, self.base, 'ph', .25), t.zeros(5))
