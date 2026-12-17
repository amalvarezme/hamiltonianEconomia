import unittest

import torch as t
from Unemployment_Forecast_Full import linked
from Unemployment_Forecast import joint
from response import SHAPES, build, fit, limits, direct, updated
from states import Certificate
import numpy as np


class MatchedResponse(unittest.TestCase):
    def test_same_budget_and_initial_parameters(self):
        for family in joint.CFG['families']:
            nets = [build(family, shape, 801) for shape in SHAPES]
            for other in nets[1:]:
                for x, y in zip(nets[0].parameters(), other.parameters(), strict=True):
                    self.assertTrue(t.equal(x, y))
            self.assertEqual(nets[0].head.out_features, 2)

    def test_envelopes_include_stationary_values_and_preserve_orientation(self):
        a = t.tensor([1., -1., -.5])
        g = t.ones_like(a)
        lo = t.tensor([.5, -2., -2.])
        hi = t.tensor([2., -.5, 2.])
        for shape in SHAPES:
            lower, upper = limits(shape, lo, hi, a, g)
            grid = lo + (hi-lo) * t.linspace(0, 1, 301)[:, None]
            vals = direct(shape, grid, a, g)
            self.assertTrue((lower <= vals + 1e-12).all())
            self.assertTrue((upper >= vals - 1e-12).all())
            self.assertTrue((lower[:2] > 0).all())
            self.assertLess(lower[2], 0)
            self.assertGreater(upper[2], 0)
            if shape == 'cayley':
                t.testing.assert_close(upper, t.tensor([1., 1., .5]))

    def test_response_reuses_history_and_holds_the_anchor(self):
        ctx = linked.setup()
        tr, val = linked.v4(ctx, 'train'), linked.v4(ctx, 'val')
        cert = Certificate(np.zeros(len(val['keys'])), np.zeros(len(val['keys'])),
                           np.zeros(len(val['keys']), dtype=bool))
        revised = updated(val, cert)
        for k in ['x', 'country', 'base', 'index']:
            self.assertIs(revised[k], val[k])
        for name in SHAPES:
            model, selected, log = fit(tr, val, 'gru', name, 801, epochs=2)
            self.assertEqual(selected, 1 + min(range(2), key=lambda i: log[i]['val_mae']))
            self.assertEqual(joint.decision(revised, *model(revised)).count_nonzero().item(), 0)
