"""Numerical and design controls for the v4b.3 transfer audit."""
import unittest

import numpy as np
import torch

import evaluate_v4b3 as v


class Transfer(unittest.TestCase):
    def test_gates_and_corner_fields(self):
        z = np.array([[0., 0.], [.1, -.4], [3., 1.], [-.2, .07]])
        teacher = v.System(900)
        g = v.gates(z, teacher.directions[0])
        self.assertEqual(g['directional'].shape, (4, 2))
        self.assertLess(g['localized'][2, 0], g['localized'][1, 0])
        for weights in g.values():
            self.assertTrue((weights >= 0).all())
            self.assertTrue((weights.sum(-1) <= 1).all())
            for corner in v.corners(weights.shape[-1]):
                dj, dr = v.increments(z, weights, corner)
                np.testing.assert_allclose((dj-dr) @ z[..., None], 0, atol=1e-12)
                self.assertGreater(np.linalg.eigvalsh(dr).min(), -.243)

    def test_independent_oracle_and_interval(self):
        system = v.System(901)
        (history, w, y), (x0, order) = v.generate(system, 902, 8)
        self.assertEqual(history.shape, (8, 30))
        torch.testing.assert_close(v.src.predict(system, x0, w, 12), y, rtol=0, atol=1e-8)
        scores, _ = v.src.game(system, x0, w, order)
        margins = v.reference(system, x0, w, order)
        np.testing.assert_allclose(margins['source'], v.src.margin(scores), rtol=0, atol=1e-8)
        for margin in margins.values():
            np.testing.assert_allclose(margin[~v.src.active_cells(order)], 0, atol=1e-8)
        self.assertGreater(np.max(abs(margins['directional']-margins['localized'])), .01)

    def test_paired_gains_use_systems_not_cells(self):
        results = [dict(structural=dict(sensitivity=.9, false_positive=.2),
                        spread=dict(sensitivity=.5, false_positive=.6)),
                   dict(structural=dict(sensitivity=.6, false_positive=.5),
                        spread=dict(sensitivity=.8, false_positive=.1))]
        out = v.paired(results, 'spread', np.array([[0, 0], [1, 1], [0, 1]]))
        np.testing.assert_allclose(out['mean'], [.1, 0], atol=1e-12)
        self.assertEqual(out['joint_wins'], 1)
        self.assertEqual(out['n'], 2)
