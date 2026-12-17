import unittest
import numpy as np

import states


class Certificates(unittest.TestCase):
    def test_interval_classification_and_scope(self):
        out = states.classify(np.array([-2, 1, 0, -1, 0, -1, 1e-12, 0.]),
                              np.array([-1, 2, 0, 0, 1, 1, 1e-12, 0.]),
                              np.array([True]*7 + [False]))
        self.assertEqual(list(out), ['-', '+', 'zero', '?', '?', '?', '?', 'invalid'])

    def test_exact_zero_does_not_require_zero_off_diagonals(self):
        shown = np.full((1, 3, 3), 10.)
        shown[0, 0, 0] = np.nan
        result = states.bounds(shown, (np.full((1, 3), 29.), np.full((1, 3), 31.),
                                       np.array([[89., 91.]])))
        self.assertEqual(result.label.tolist(), ['zero'])
        self.assertEqual((result.lo[0], result.hi[0]), (0, 0))

    def test_infeasible_is_not_a_zero_and_missing_truth_is_not_scored(self):
        shown = np.full((1, 3, 3), 10.)
        result = states.bounds(shown, (np.zeros((1, 3)), np.ones((1, 3)), np.array([[1., 2.]])))
        self.assertEqual(result.label.tolist(), ['invalid'])
        self.assertEqual(states.truth_labels(np.array([np.nan, 0., -.1, .2])).tolist(),
                         ['unknown', 'zero', '-', '+'])
