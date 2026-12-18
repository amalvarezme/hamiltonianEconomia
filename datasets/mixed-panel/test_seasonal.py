import unittest

import numpy as np
import torch as t

import mixed as m
import seasonal


class SeasonalTermTests(unittest.TestCase):
    def setUp(self):
        self.net = seasonal.SeasonalNet(4, 6, "attention", np.zeros((6, len(m.H))), lam=.1)
        with t.no_grad():
            self.net.G.copy_(t.randn_like(self.net.G))
            self.net.D.copy_(t.randn_like(self.net.D))

    def test_four_quarter_change_has_no_seasonal_part(self):
        c, g, q0 = t.tensor([1, 5, 9, 1]), t.tensor([0, 1, 2, 3]), t.tensor([0, 1, 2, 3])
        out = self.net.seasonal(c, g, q0)
        self.assertTrue(t.allclose(out[:, m.H.index(4)], t.zeros(4)))

    def test_term_is_a_difference_of_season_levels(self):
        S = self.net.G[2] + self.net.D[7]
        out = self.net.seasonal(t.tensor([7]), t.tensor([2]), t.tensor([3]))
        self.assertAlmostEqual(out[0, 0].item(), (S[0] - S[3]).item(), places=6)

    def test_labels_split_by_target_date(self):
        d = dict(keys=[("COL", 2017 * 4 + 2)], y=np.ones((1, 4)))
        tr, ev = seasonal.labels(d, 2018)
        self.assertEqual(list(np.isnan(tr[0])), [False, True, True, True])
        self.assertEqual(list(np.isnan(ev[0])), [True, False, False, False])


if __name__ == "__main__":
    unittest.main()
