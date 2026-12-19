import math
import unittest

import render_figures as f


class FigureInputsTests(unittest.TestCase):
    def test_clock_gap_and_exact_weeks_are_different_measures(self):
        gap, profile = f.clock_inputs()
        lo,hi = gap["2024-04", 52]
        self.assertAlmostEqual(lo, 1.75978384)
        self.assertAlmostEqual(hi, 2.38039986)
        self.assertEqual(profile["October"][2], 3.9491)
        self.assertEqual(profile["October"][1], 0.)

    def test_stress_changes_the_observed_upper_not_the_model(self):
        inclusive, strict, stress = f.scenario_inputs()
        self.assertEqual(stress.model, strict.model)
        self.assertEqual(stress.observed[0], strict.observed[0])
        self.assertEqual(stress.observed[1], inclusive.observed[1])
        self.assertLess(strict.observed[1], strict.model[0])
        self.assertGreater(stress.observed[1], strict.model[0])

    def test_equal_and_unequal_retention_contacts_have_same_product(self):
        anchors = f.frontier_inputs()
        self.assertAlmostEqual(anchors.equal[0], 52.56374014, places=5)
        self.assertAlmostEqual(anchors.one_quarter[1], 50.23539519, places=5)
        self.assertTrue(math.isclose(math.prod(anchors.equal), math.prod(anchors.one_quarter)))
