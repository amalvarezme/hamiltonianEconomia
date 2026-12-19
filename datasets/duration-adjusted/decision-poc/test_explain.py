import math
import unittest

import explain


class ExplainTests(unittest.TestCase):
    def test_decomposition_and_all_sensitivities_match_the_forward_model(self):
        z = (20., .6, .8, 2., 3.)
        self.assertEqual(explain.contributions(z), (9.6, 1.6, 3.))
        expected = (.48, 16., 14., .8, 1.)
        self.assertEqual(explain.adjoint(z), expected)
        for a, b in zip(explain.finite_difference(z), expected, strict=True):
            self.assertAlmostEqual(a, b, places=6)

    def test_a_breakpoint_is_a_touch_not_an_estimated_rate(self):
        rate = explain.critical_rate(18., 0., 4.973)
        self.assertAlmostEqual(rate, math.sqrt(4.973/18.))
        self.assertIsNone(explain.critical_rate(0., 0., 1.))
        self.assertIsNone(explain.critical_rate(20., 5., 1.))
        self.assertAlmostEqual(explain.critical_rate(0., 2., 3.), .5)
        self.assertEqual(explain.critical_rate(20., 0., 20.), 1.)

    def test_midpoint_sensitivity_changes_one_group_at_a_time(self):
        low, high = (20., .5, .5, 0., 0.), (20., .8, .8, 2., 2.)
        changes = explain.width_reductions(low, high)
        self.assertEqual(changes["initial_stock"], 0.)
        self.assertGreater(changes["retention"], changes["entrants"])

    def test_real_strict_clock_example_keeps_the_original_envelope(self):
        rows, error = explain.cards(explain.HERE / "public-results")
        self.assertEqual(len(rows), 120)
        row = next(r for r in rows if (r["origin"], r["clock"], r["cutoff"], r["horizon_weeks"], r["scenario"])
                   == ("2024-04", "search", "53", "26", "broad"))
        self.assertEqual(row["compatibility"], "disjoint")
        self.assertAlmostEqual(row["overlap_floor_touch"], .52563740, places=7)
        self.assertEqual(row["dominant_width_group"], "retention")
        self.assertLess(error, 1e-6)
