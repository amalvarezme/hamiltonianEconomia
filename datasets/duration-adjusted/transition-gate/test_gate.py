import unittest

import numpy as np

import gate


class GateTests(unittest.TestCase):
    def test_hamiltonian_matches_forward_with_carry_in_and_missing_mass(self):
        stock = np.array([[30., 10.]])
        q = np.array([[.5] * 6])
        entries = np.zeros((1, 6, 3))
        entries[0, (2, 3, 5), (1, 1, 2)] = [8, 120, 3]
        low = (q, entries)
        bounds = gate.reach(stock, low, low)
        # Age-9 entrants after month 3 do not reach 12 during this horizon.
        np.testing.assert_allclose(bounds, [[30 / 64 + 1 + 3, 40 / 64 + 1 + 3]])
        np.testing.assert_allclose(gate.forward(stock, low, low), bounds)

    def test_observable_uses_only_past_and_oracle_does_not_read_outcomes(self):
        normal = gate.simulate(123, 4)
        shock = gate.simulate(123, 4, shock=True)
        a, b = (gate.inputs(data) for data in (normal, shock))
        index = 48 - gate.ORIGINS[0]
        np.testing.assert_array_equal(a[0][:, index], b[0][:, index])
        for left, right in zip(a[2], b[2]):
            np.testing.assert_array_equal(left[:, index], right[:, index])
        self.assertFalse(np.array_equal(a[3][0][:, index], b[3][0][:, index]))
        shock["truth"][:] = -73
        for left, right in zip(b[3], gate.inputs(shock)[3]):
            np.testing.assert_array_equal(left, right)

    def test_signed_calibration_preserves_center_and_scores_whole_release(self):
        raw = np.tile([2., 5., 8.], (9, 1))
        label = np.tile([3., 6.], (9, 1))
        self.assertEqual(gate.offset(raw, label), -1.)
        np.testing.assert_array_equal(gate.calibrate(raw, -1.), np.tile([3., 5., 7.], (9, 1)))
        label[-1] = [1., 10.]
        self.assertEqual(gate.offset(raw, label), 2.)

    def test_matched_baseline_receives_same_ranges_and_recent_estimates(self):
        data = gate.simulate(123, 4)
        features, _, observed, _, norm = gate.inputs(data)
        direct, matched = gate.feature_sets(features, observed)
        np.testing.assert_array_equal(direct, features)
        t = gate.ORIGINS[0]
        q = data["matched"][:, t-6:t].mean(axis=1) / 120
        e = data["sampled_entries"][:, t-6:t].sum(axis=1) * norm[:, :1] / 1.8
        np.testing.assert_allclose(matched[:, 0, -4:], np.column_stack((q, e)))
        np.testing.assert_array_equal(matched[..., -12:-11], observed[0][..., :1])


if __name__ == "__main__":
    unittest.main()
