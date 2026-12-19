"""Resolution and independent-oracle checks for the r07 fallback pilot."""
import unittest

import numpy as np

import evaluate_v4b5 as v


class CoarseSigns(unittest.TestCase):
    def test_sum_before_hull_and_never_replace_a_fine_release(self):
        j = np.array([[9., 1., 0., 3., 7.], [-8., 1., 2., 2., 3.]])
        internal = np.array([[.3, -.1, .01, .5, .9], [.3, -.5, .4, -.1, .8]])
        direct = np.array([[.1, -.3, .5, 0., 1.], [-.1, -.1, .8, 0., 1.]])
        fine = np.array([0, 0, 0, 0, -1])
        decision = v.choose(fine, j, internal-j, direct)
        np.testing.assert_array_equal(decision['internal'], [1, -1, 0, 0, 0])
        np.testing.assert_array_equal(decision['pair'], [False, True, False, False, False])
        self.assertTrue(np.all(decision['eligible'] == (fine == 0)))

    def test_proxy_budget_and_near_zero_reference(self):
        eligible = np.array([True, True, True, True, False])
        pred, keep = v.matched(np.array([-.2, .8, -.3, .2, 3.]), eligible, 3)
        np.testing.assert_array_equal(pred, [-1, 1, -1, 0, 0])
        truth = np.array([-.3, -.2, .01, .1, 2.])
        stats = v.tally(eligible, keep, pred, truth)
        self.assertEqual([stats[k] for k in ('eligible','released','correct','opposite','near_zero')],
                         [4, 3, 1, 1, 1])
        self.assertAlmostEqual(stats['unsupported'], 2/3)
        self.assertEqual(stats['recovery'], .25)
        self.assertIsNone(v.tally(eligible, pred == 2, pred, truth)['unsupported'])

    def test_permuted_physical_inputs_match_direct_and_trajectory_oracles(self):
        system = v.prev.System(421)
        # Force this edge case only in the fixture; target systems jitter active ports.
        system.ports[1, 0] = 0.
        (_, w, _), (origin, order) = v.prev.generate(system, 422, 8)
        internal, direct = v.oracle(system, origin, w, order)
        phi, _ = v.src.game(system, origin, w, order)
        np.testing.assert_allclose(internal, phi[..., 1]+phi[..., 3], atol=1e-8, rtol=0)
        np.testing.assert_allclose(direct, phi[..., 4], atol=1e-8, rtol=0)
        np.testing.assert_allclose(direct[order == 1], 0)
        self.assertGreater(abs(internal[order == 1]).max(), .01)
