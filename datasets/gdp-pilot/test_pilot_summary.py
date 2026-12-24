import unittest

import pilot_summary as sm


class Reproduction(unittest.TestCase):
    A = {("801", "AUT", "8000", "1"): (5., 5.1)}

    def test_within_tolerance_and_same_cells(self):
        self.assertTrue(sm.reproduces(self.A, {("801", "AUT", "8000", "1"): (5., 5.1009)})[0])
        self.assertFalse(sm.reproduces(self.A, {("801", "AUT", "8000", "1"): (5., 5.102)})[0])
        self.assertFalse(sm.reproduces(self.A, {**self.A, ("802", "AUT", "8000", "1"): (5., 5.1)})[0])
        self.assertFalse(sm.reproduces({}, {})[0])


class Common(unittest.TestCase):
    def test_every_arm_is_scored_on_the_same_cells(self):
        e = sm.common({"A": {1: 1., 2: 2.}, "B": {2: 3., 3: 1.}})
        self.assertEqual(e, {"A": {2: 2.}, "B": {2: 3.}})


if __name__ == "__main__":
    unittest.main()
