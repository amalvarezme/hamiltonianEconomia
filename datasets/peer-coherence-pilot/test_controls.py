import math
import unittest

import numpy as np

from controls import predict


def rates(unemployment, participation=60):
    u = np.asarray(unemployment, dtype=np.float64)
    p = np.broadcast_to(participation, u.shape)
    return np.column_stack((p, p * (1 - u / 100), u))


class ControlsTests(unittest.TestCase):
    def test_predictions_are_finite_percentages_without_input_mutation(self):
        series = rates([5] * 8)
        before = series.copy()
        series.flags.writeable = False
        for h in (1, 4):
            result = predict([series], h, starts=[2020 * 4])
            self.assertEqual(set(result), {"B0", "B1", "B2", "B3", "B4"})
            for value in result.values():
                self.assertIs(type(value), float)
                self.assertTrue(math.isfinite(value))
                self.assertAlmostEqual(value, 5)
        np.testing.assert_array_equal(series, before)

    def test_persistence_and_seasonal_naive_use_target_relative_dates(self):
        series = rates([1, 2, 3, 4, 9, 6, 7, 8])
        one = predict([series], 1, starts=[0])
        four = predict([series], 4, starts=[0])
        self.assertEqual((one["B0"], one["B1"]), (8, 9))
        self.assertEqual((four["B0"], four["B1"]), (8, 8))

    def test_dynamic_regression_uses_exog_at_target_minus_four(self):
        rng = np.random.default_rng(52)
        p = rng.uniform(55, 65, 64)
        e = rng.uniform(45, 50, 64)
        u = np.r_[np.full(4, 10.0), 10 + 0.7 * (p[:-4] - 60)]
        series = np.column_stack((p, e, u))
        for h in (1, 4):
            observed = predict([series], h, starts=[0])["B2"]
            self.assertAlmostEqual(observed, 10 + 0.7 * (p[h - 5] - 60), delta=0.15)

    def test_dynamic_regression_models_seasonal_errors(self):
        series = np.column_stack((np.full(24, 60), np.full(24, 50), np.tile([5., 8., 11., 8.], 6)))
        one = predict([series], 1, starts=[0])["B2"]
        four = predict([series], 4, starts=[0])["B2"]
        self.assertAlmostEqual(one, 5, delta=1.0)
        self.assertAlmostEqual(four, 8, delta=0.5)

    def test_dynamic_regression_does_not_join_regression_lags_across_breaks(self):
        earlier = rates([45, 50, 30, 55], participation=90)
        latest = rates([1, 2, 3, 4, 3, 5, 2, 6])
        for h in (1, 4):
            self.assertEqual(
                predict([earlier, latest], h, starts=[0, 4])["B2"],
                predict([latest], h, starts=[4])["B2"],
            )

    def test_damped_drift_uses_only_historical_pairs_in_matching_calendar_phase(self):
        earlier = rates([1, 10, 14, 40, 3, 12, 20, 45])
        latest = rates([25, 32, 9, 13, 20, 28, 7, 19])
        self.assertAlmostEqual(predict([earlier, latest], 1, starts=[0, 10])["B3"], 19 + (4 + 8 + 7) / 6)
        self.assertAlmostEqual(predict([earlier, latest], 4, starts=[0, 10])["B3"], 21)

    def test_markov_forecast_powers_the_fitted_quarterly_transition(self):
        u = np.arange(10, 26, 2, dtype=np.float64)
        series = rates(u, participation=50)
        # The fixed 0.01 population-share retention prior gives 2 points of
        # exposure in these unemployment units (0.01 * 100 / 0.5).
        stay_e = 1 - (u[-1] - u[0]) / ((100 - u[:-1]).sum() + 2)
        for h in (1, 4):
            expected = 100 - (100 - u[-1]) * stay_e**h
            self.assertAlmostEqual(predict([series], h, starts=[0])["B4"], expected)

    def test_markov_forecast_does_not_count_breaks_as_transitions(self):
        earlier = rates([4] * 8)
        latest = rates([20] * 8)
        for h in (1, 4):
            self.assertAlmostEqual(predict([earlier, latest], h, starts=[0, 8])["B4"], 20)

    def test_markov_retention_prior_preserves_a_positive_forecast_labor_force(self):
        # In the observed transitions, all employment moved to inactivity.
        # The last quarter has employment again, but no unemployment.
        series = rates([50, *([100] * 6), 0], [75, *([37.5] * 7)])
        for h in (1, 4):
            self.assertEqual(predict([series], h, starts=[0])["B4"], 0)
