"""v4b.7: no peeking, no credit for abstaining, matched budgets."""
import unittest

import numpy as np

import evaluate_v4b7 as v


class Calibration(unittest.TestCase):
    def test_majority_materiality_and_baseline(self):
        estimates = np.array([[.1, -.1, .01, .5], [.2, -.2, -.1, .5],
                              [-.4, -.5, .01, .5], [-.4, .1, .1, .5],
                              [-.4, .1, .1, .5], [-.4, .1, .1, .5]])
        np.testing.assert_equal(v.vote(estimates, (3, 2, .01)), [1, -1, 0, 1])
        np.testing.assert_equal(v.vote(estimates, v.BASELINE), [0, 0, 0, 1])
        np.testing.assert_equal(v.vote(estimates, None), np.zeros(4))

    def test_cluster_guard_sparse_support_and_tie_breaking(self):
        # Equal totals, but clustered failures should not pass.
        self.assertLess(v.guard(np.full(12, 5), np.full(12, 100)), .1)
        self.assertGreater(v.guard(np.array([60]+[0]*11), np.full(12, 100)), .1)
        self.assertIsNone(v.guard(np.zeros(12), np.array([9]+[20]*11)))
        self.assertIsNone(v.guard(np.zeros(12), np.zeros(12)))
        x = np.ones((12, 6, 20))
        y = np.ones((12, 20))
        self.assertEqual(v.select(x, y, y > 0)['rule'], (6, 6, .4))
        self.assertIsNone(v.select(x, -y, y > 0)['rule'])

    def test_per_port_gate_does_not_hide_failure_or_replace_fine(self):
        values = np.ones((6, 4))
        eligible = np.array([True, True, False, True])
        y = np.array([1., -.3, 2., .01])
        stats = v.evaluate_rule(values, eligible, y, v.BASELINE)
        self.assertEqual((stats['correct'], stats['opposite'], stats['near_zero']), (1, 1, 1))
        self.assertEqual(stats['released'], stats['matched_released'])
        self.assertAlmostEqual(stats['unsupported'], 2/3)
        silent = v.evaluate_rule(values, eligible, y, None)
        self.assertEqual(silent['recovery'], 0.)
        self.assertIsNone(silent['unsupported'])

    def test_train_calibration_and_test_seeds_are_disjoint(self):
        seeds = [seed for i in range(5) for seed in v.block_seeds(i)]
        self.assertEqual(len(seeds), 5*(2+6+48))
        self.assertEqual(len(set(seeds)), len(seeds))
