import unittest

import numpy as np

import mixed as m
import seasonfix as sf


def toy():
    keys = [("COL", o) for o in range(2010 * 4, 2015 * 4)]
    season0 = np.array([o % 4 for _, o in keys])
    y = np.full((len(keys), 4), np.nan)
    y[:, 0] = np.where((season0 + 1) % 4 == 0, 2., -2. / 3)          # a Q1 jump, paid back over the year
    return dict(keys=keys, y=y, season0=season0, country=np.full(len(keys), m.COUNTRY["COL"]))


class InitTests(unittest.TestCase):
    def setUp(self):
        self.orig = m.ridge_features
        m.ridge_features = lambda d, idx, stats, kind: (np.zeros((len(idx), 3)), 0)
        sf.m.ridge_features = m.ridge_features

    def tearDown(self):
        m.ridge_features = sf.m.ridge_features = self.orig

    def test_levels_reproduce_the_seasonal_change_and_are_centred(self):
        d = toy()
        G, D = sf.season_init(d, np.arange(len(d["y"])), None, d["y"], np.zeros((3, 4)))
        c = m.COUNTRY["COL"]
        S = G[m.GROUPS.index("Pacific Alliance")] + D[c]
        self.assertAlmostEqual(S.mean(), 0, places=9)
        self.assertAlmostEqual(S[0] - S[3], 2., places=9)               # change into Q1
        self.assertAlmostEqual(S[1] - S[0], -2. / 3, places=9)

    def test_only_training_rows_are_used(self):
        d = toy()
        tr = np.arange(10)
        G1, D1 = sf.season_init(d, tr, None, d["y"], np.zeros((3, 4)))
        y = d["y"].copy()
        y[10:, 0] = 99.
        G2, D2 = sf.season_init(d, tr, None, y, np.zeros((3, 4)))
        self.assertTrue(np.allclose(G1, G2) and np.allclose(D1, D2))



class DefaultTests(unittest.TestCase):
    """posthoc.fit, the canonical training, starts the seasonal levels from season_init by default."""

    @classmethod
    def setUpClass(cls):
        import seasonal as sz
        cls.d = d = sz.prepare()
        n = len(d["y"])
        cls.tr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * 2016])
        cls.y, _ = sz.labels(d, 2016)
        cls.stats = m.fit_stats(d, cls.tr)
        F, nfe = m.ridge_features(d, cls.tr, cls.stats, sz.KIND)
        cls.W = m.ridge(F, cls.y[cls.tr], 1., nfe)

    def test_default_starts_from_season_init(self):
        import posthoc as ph
        net, _ = ph.fit(self.d, self.tr, self.y, None, None, self.stats, 801, self.W, 0, None)
        G, D = ph.season_init(self.d, self.tr, self.stats, self.y, self.W)
        self.assertTrue(np.allclose(net.G.detach().numpy(), G, atol=1e-6))
        self.assertTrue(np.allclose(net.D.detach().numpy(), D, atol=1e-6))
        self.assertGreater(np.abs(G).max(), .1)

    def test_init_false_keeps_the_zero_start(self):
        import posthoc as ph
        net, _ = ph.fit(self.d, self.tr, self.y, None, None, self.stats, 801, self.W, 0, None, init=False)
        self.assertEqual(float(net.G.abs().sum() + net.D.abs().sum()), 0.)


if __name__ == "__main__":
    unittest.main()
