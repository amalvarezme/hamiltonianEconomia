import unittest
import numpy as np

import matched


class Matched(unittest.TestCase):
    def test_mask_only_control_is_matched(self):
        s={'x':np.ones((2,11,40)), 'b':np.zeros((2,3))}
        m=matched.mask(s)
        self.assertEqual(m['x'][:,6:].sum(),0)
        np.testing.assert_array_equal(m['x'][:,:6],s['x'][:,:6])
        np.testing.assert_array_equal(s['x'],1.)
        self.assertIs(s['b'],m['b'])
        self.assertEqual(set(m),set(s))

    def test_readback(self):
        import csv
        with (matched.ROOT/'MatchedResults'/'scores.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),2 * (2 * (19 + 1) + 1))
        self.assertEqual(len({(x["frequency"], x["h"], x["country"], x["method"]) for x in rows}),len(rows))
        for r in rows:
            self.assertAlmostEqual(float(r['with_values'])-float(r['masks_only']),float(r['delta_pp']))
