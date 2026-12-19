"""Checks for output-only pH fitting and scenario attribution in v4b.2."""
import unittest

import numpy as np
import torch

import evaluate_v4b2 as v


class OutputOnly(unittest.TestCase):
    def test_history_and_scenario_only(self):
        data = v.simulate(90, 8)
        history, w, y = data
        self.assertEqual(history.shape, (8, 30))
        self.assertEqual(w.shape, (8, 4))
        self.assertEqual(y.shape, (8, 12))
        model = v.Student()
        x = model.initial(history)
        torch.testing.assert_close(x[:, 0], history[:, 5])
        v.predict(model, history, w, 6).square().mean().backward()
        for p in model.parameters():
            self.assertTrue(torch.isfinite(p.grad).all())
            self.assertGreater(p.grad.abs().max().item(), 0)

    def test_independent_nonlinear_oracle_and_equivalent_fields(self):
        data, truth = v.simulate(43, 8, reference=True)
        hist, w, y = data
        origin, order = truth
        teacher = v.Teacher()
        full = v.predict(teacher, origin, w, 12)
        torch.testing.assert_close(full, y, atol=1e-8, rtol=0)
        base = v.predict(teacher, torch.zeros_like(origin), w, 6)
        twice = v.predict(teacher, torch.zeros_like(origin), w*2, 6)
        self.assertGreater((twice - 2*base).abs().max().item(), 1e-4)
        scores, _ = v.game(teacher, origin, w, order)
        active = v.active_cells(order)
        self.assertEqual(int(active.sum()), 72)
        np.testing.assert_allclose(scores[~active], 0, atol=1e-8)
        for a in (-.8, .8):
            altered, _ = v.game(teacher, origin, w, order, a)
            np.testing.assert_allclose(altered[..., 0], scores[..., 0], atol=1e-8)
            np.testing.assert_allclose(altered[..., 1], scores[..., 1]+a*scores[..., 2], atol=1e-8)
            np.testing.assert_allclose(altered[..., 1]+altered[..., 3],
                                       scores[..., 1]+scores[..., 3], atol=1e-8)

    def test_equal_budget_denominators_and_boundaries(self):
        margin = np.array([.11, -.15, .01, -.01, -.12, .2])
        sign = np.array([1., 1., 0., 0., 1., 0.])
        pred = np.array([0., -.1, 0., 0., .1, 0.])
        report = v.score(margin, sign, pred, v.top(np.arange(6), .5))
        self.assertEqual(report['withheld'], 3)
        self.assertEqual(report['sensitivity'], .5)
        self.assertEqual(report['false_positive'], .5)
        self.assertEqual(report['stable_error'], 1.)
        self.assertIsNone(v.score(margin, sign, pred, np.ones(6, bool))['stable_error'])
