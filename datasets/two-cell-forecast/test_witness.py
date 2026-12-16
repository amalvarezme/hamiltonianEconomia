import unittest

import numpy as np
import torch as t

from cell_design import INC, PAIRS, bounds, capacity, widths
from witness import extrema


class Counterexample(unittest.TestCase):
    def test_independent_continuous_and_attainment(self):
        rng = np.random.default_rng(14)
        m = np.hstack([rng.dirichlet(np.ones(3), size=30) for _ in range(2)])
        w = rng.normal(size=(len(m), 9))
        calculated = widths(t.tensor(w), capacity(m)).numpy()
        for k, pair in enumerate(PAIRS):
            low, high = extrema(m, w, pair)
            for a in (low, high):
                self.assertTrue(a.min() >= -1e-12)
                np.testing.assert_allclose(a @ INC.T, m, atol=1e-12)
            np.testing.assert_allclose(low[:, pair], high[:, pair], atol=1e-12)
            gap = ((high-low)*w).sum(1)
            np.testing.assert_allclose(gap, calculated[:, k], atol=1e-12)
            post = bounds(m, w, pair, low[:, pair])
            np.testing.assert_allclose(post[:, 1]-post[:, 0], gap, atol=1e-12)

    def test_same_fit_not_same_measurement_penalty(self):
        m = np.full((1, 6), 1/3)
        w = t.tensor([[1., 0, 0, 0, 0, 0, 0, 0, 0], [1., 2, 0, 4, 8, 0, 0, 0, 0]], dtype=t.float64)
        budget = widths(w, capacity(m)).amin(1)
        self.assertEqual(float(budget[0]), 0.)
        self.assertGreater(float(budget[1]), 0.)
