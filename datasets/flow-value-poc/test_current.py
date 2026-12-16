"""Test the circulation counterexample, sign-sensitive gains and frozen join."""
import json
import unittest

import numpy as np

from current import GATE_PP, artifacts, paired_effect, rate, summarize


class CurrentTests(unittest.TestCase):
    def setUp(self):
        self.zero = np.array([[.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
        self.full = self.zero + .1 * np.array([[0., 1., -1.], [-1., 0., 1.], [1., -1., 0.]])
        self.pi = np.ones(3) / 3
        self.x = np.array([.7, .2, .1])

    def test_distinct_flows_same_projected_rate_at_stationarity(self):
        self.assertGreater(np.abs(self.full - self.zero).mean(), 0)
        effect = paired_effect(self.pi, self.full, self.zero, self.pi)
        self.assertAlmostEqual(effect["shift_pp"], 0)
        self.assertAlmostEqual(effect["gain_zero_pp"], 0)
        self.assertAlmostEqual(effect["distance_tv"], 0)

    def test_exact_finite_change_contributions_and_absolute_loss_bound(self):
        z, ref = self.x @ self.full, self.x @ self.zero
        effect = paired_effect(self.x, self.full, self.zero, z)
        np.testing.assert_allclose(self.x @ (self.full - self.zero), [-.01, .06, -.05])
        self.assertAlmostEqual(effect["shift_pp"], rate(z) - rate(ref))
        self.assertAlmostEqual(effect["shift_pp"], effect["u_term_pp"] + effect["e_term_pp"])
        self.assertGreater(effect["shift_pp"], GATE_PP)
        self.assertAlmostEqual(effect["gain_zero_pp"], effect["shift_pp"])
        reverse = paired_effect(self.x, self.full, self.zero, ref)
        self.assertAlmostEqual(reverse["gain_zero_pp"], -effect["shift_pp"])

    def test_directional_gate_is_date_level_and_no_seed_count_inflation(self):
        common = dict(full_mae_pp=1., zero_mae_pp=1., seasonal_mae_pp=1.)
        # A low exposure country's date cannot enter the high cohort.
        rows = [
            dict(common, country="A", period="1", exposure_pp=.009, gain_zero_pp=.005),
            dict(common, country="B", period="1", exposure_pp=.011, gain_zero_pp=-.009),
        ]
        high = summarize(rows, "high")
        self.assertEqual((high["dates"], high["countries"]), (1, 1))
        self.assertAlmostEqual(high["gain_zero_pp"], -.009)
        self.assertAlmostEqual(summarize(rows, "all")["coverage"], 1)
        self.assertAlmostEqual(high["coverage"], .5)

    def test_frozen_release_joins_exact_same_countries_dates_and_seeds(self):
        files = artifacts()
        result = json.loads(files["summary.json"])
        q_provenance = result["provenance"]["Q"]
        m_provenance = result["provenance"]["M"]
        self.assertEqual(q_provenance["windows"], 280)
        self.assertEqual(m_provenance["windows"], 97)
        self.assertEqual(set(result["scopes"]), {"Q_common", "Q_available", "M_available"})
        for model in ("markov", "ctmc", "ph"):
            self.assertEqual(result["scopes"]["Q_common"][model]["all"]["dates"], 240)
            self.assertEqual(result["scopes"]["Q_available"][model]["all"]["dates"], 280)
            self.assertEqual(result["scopes"]["M_available"][model]["all"]["dates"], 97)
        codes = [line.split(",")[2] for line in files["country.csv"].splitlines()[1:]]
        self.assertEqual(len(codes), 30 * 3)
        self.assertNotIn("COL", codes)
        self.assertTrue({"USA", "AUS", "URY"}.issubset(codes))
        self.assertLess(q_provenance["max_oracle_target_residual"], 1e-8)
        self.assertLess(m_provenance["max_oracle_target_residual"], 1e-8)


if __name__ == "__main__":
    unittest.main()
