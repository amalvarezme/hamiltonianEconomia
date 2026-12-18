import unittest

import numpy as np

import eurostat
import explain3


class ContrastTests(unittest.TestCase):
    def test_counterclockwise_rotation_has_positive_w_and_damping(self):
        th, r = .1, .97                       # y lags x: counterclockwise with x on the horizontal axis
        M = r * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        z = [np.array([1., 0.])]
        for _ in range(200):
            z.append(M @ z[-1])
        Z = np.array(z[:-1]); DZ = np.diff(np.array(z), axis=0)
        _, w, d = explain3.fit(Z, DZ)
        self.assertGreater(w, 0)
        self.assertGreater(d, 0)

    def test_quarter_index_and_checksums(self):
        self.assertEqual(eurostat.quarter("2010-Q3"), 2010 * 4 + 2)
        d = eurostat.load()                   # raises on a checksum mismatch
        self.assertTrue(all(0 < r["wage_share"] < 100 for r in d.values() if "wage_share" in r))


if __name__ == "__main__":
    unittest.main()
