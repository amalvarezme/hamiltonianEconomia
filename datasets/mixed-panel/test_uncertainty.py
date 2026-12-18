import unittest

import uncertainty as u


class QuantileTests(unittest.TestCase):
    def test_finite_sample_level(self):
        v = list(range(1, 20))                       # n = 19: ceil(20 * 0.9) = 18th smallest
        self.assertEqual(u.quantile(v, .1), 18)

    def test_calibration_uses_only_earlier_folds(self):
        res = u.intervals()
        first = min(r["fold"] for r, _ in res["conformal, by horizon"])
        self.assertEqual(first, u.FIRST)


if __name__ == "__main__":
    unittest.main()
