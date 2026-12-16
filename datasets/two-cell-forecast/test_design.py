from collections import defaultdict
from itertools import combinations_with_replacement
import unittest

import numpy as np
import torch

from cell_design import PAIRS, bounds, capacity, widths


class ExactDesign(unittest.TestCase):
    def test_exhaustive_six_units(self):
        # Independent truth: integer microtables, not graph bases.
        groups = defaultdict(list)
        for cells in combinations_with_replacement(range(9), 6):
            f = np.bincount(cells, minlength=9).reshape(3, 3)
            m = (*f.sum(1), *f.sum(0))
            if min(m) > 0:
                groups[m].append(f.ravel())
        rng = np.random.default_rng(42)
        for m, rows in groups.items():
            w = rng.integers(-7, 8, 9)
            scores = np.array(rows) @ w
            pair_range = widths(torch.tensor(w[None], dtype=torch.float64),
                                capacity(np.array([m])))[0].numpy()
            for k, pair in enumerate(PAIRS):
                groups_by_value = defaultdict(list)
                for f, score in zip(rows, scores):
                    groups_by_value[tuple(f[list(pair)])].append(score)
                actual = [[min(v), max(v)] for v in groups_by_value.values()]
                expected = max(hi-lo for lo, hi in actual)
                self.assertAlmostEqual(pair_range[k], expected)
                got = bounds(np.tile(m, (len(actual), 1)), np.tile(w, (len(actual), 1)),
                             pair, np.array(list(groups_by_value)))
                np.testing.assert_allclose(got, actual, atol=1e-10)
        self.assertEqual(len(groups), 100)

    def test_gauge_and_positive_homogeneity(self):
        torch.manual_seed(4)
        m = np.array([[.58, .06, .36, .59, .05, .36]])
        cap = capacity(m)
        w = torch.randn(1, 9, dtype=torch.float64, requires_grad=True)
        offsets = (torch.randn(3, 1) + torch.randn(1, 3)).double().reshape(1, 9)
        exact = widths(w, cap)
        torch.testing.assert_close(widths(2*w+offsets, cap), 2*exact, atol=1e-6, rtol=1e-6)
        val = exact.min()
        val.backward()
        torch.testing.assert_close((w*w.grad).sum(), val)

    def test_impossible_pair_rejected(self):
        with self.assertRaises(ValueError):
            bounds(np.ones((1, 6)), np.ones((1, 9)), (0, 1), np.ones((1, 2)))
