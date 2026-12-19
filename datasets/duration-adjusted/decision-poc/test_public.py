import unittest
from decimal import Decimal as D

import public


class PublicTests(unittest.TestCase):
    def test_age_intervals_do_not_turn_unknown_duration_into_zero(self):
        self.assertEqual(public.age_interval(None, (15,17), "minimum"), (0,17))
        self.assertEqual(public.age_interval(54, None, "minimum"), (0,54))
        self.assertEqual(public.age_interval(54, (52,53), "minimum"), (52,53))

    def test_future_uses_origin_denominator_and_checks_interval_overlap(self):
        self.assertEqual(public.normalized((D(20),D(35)),D(200)), (10.,17.5))
        self.assertEqual(public.compatibility((20,30),(10,19)), "disjoint")
        self.assertEqual(public.compatibility((10,20),(20,22)), "partial")
        self.assertEqual(public.compatibility((10,20),(11,12)), "full")
