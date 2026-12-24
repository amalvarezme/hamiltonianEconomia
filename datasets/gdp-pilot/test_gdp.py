import unittest

import numpy as np

import gdp
import mixed as m


def toy_panel(countries=("AUT", "COL"), start=2000 * 4, n=20):
    base = dict.fromkeys(m.RATES + m.STRUCTURE + m.FLOWS, np.nan)
    return {(c, start + i): dict(base, une15=5. + .1 * i, brk=0) for c in countries for i in range(n)}


class Growth(unittest.TestCase):
    def test_four_quarter_log_growth_times_100(self):
        lv = {8000: 100., 8001: 101., 8004: 110., 8005: 101.}
        g = gdp.growth(lv)
        self.assertEqual(sorted(g), [8004, 8005])
        self.assertAlmostEqual(g[8004], 100 * np.log(1.1))
        self.assertAlmostEqual(g[8005], 0.)

    def test_levels_after_2022q4_are_cut(self):
        lv = gdp.cut({2022 * 4 + 3: 1., 2023 * 4: 2.})
        self.assertEqual(list(lv), [2022 * 4 + 3])


def jsonstat(s_adj, units, times, cells):
    cats = lambda names: {"category": {"index": {n: i for i, n in enumerate(names)}}}
    flat = {}
    for (a, u, p), v in cells.items():
        flat[str((s_adj.index(a) * len(units) + units.index(u)) * len(times) + times.index(p))] = v
    return dict(id=["s_adj", "unit", "time"], size=[len(s_adj), len(units), len(times)], value=flat,
                dimension=dict(s_adj=cats(s_adj), unit=cats(units), time=cats(times)))


class Selection(unittest.TestCase):
    T = ["2022-Q3", "2022-Q4"]

    def test_unadjusted_first_then_the_longest_unit(self):
        j = jsonstat(["NSA", "SCA"], ["CLV_I10", "CLV10_MNAC"], self.T,
                     {("NSA", "CLV_I10", "2022-Q4"): 1., ("NSA", "CLV10_MNAC", "2022-Q3"): 2.,
                      ("NSA", "CLV10_MNAC", "2022-Q4"): 3., ("SCA", "CLV_I10", "2022-Q3"): 9.})
        self.assertEqual(gdp.pick(j), ("NSA", "CLV10_MNAC", {2022 * 4 + 2: 2., 2022 * 4 + 3: 3.}))

    def test_adjusted_only_where_unadjusted_is_missing_and_none_when_empty(self):
        j = jsonstat(["NSA", "SCA"], ["CLV_I10"], self.T, {("SCA", "CLV_I10", "2022-Q4"): 4.})
        self.assertEqual(gdp.pick(j)[:2], ("SCA", "CLV_I10"))
        self.assertIsNone(gdp.pick(jsonstat(["NSA"], ["CLV_I10"], self.T, {})))


class Alignment(unittest.TestCase):
    def windows(self, lag):
        panel = toy_panel()
        series = {c: {q: float(q) for _, q in panel} for c in ("AUT", "COL")}   # value encodes its quarter
        d = gdp.samples(gdp.augment(panel, series, lag=lag))
        return d, d["x"][:, :, gdp.channel()]

    def test_window_ends_at_the_origin(self):
        d, x = self.windows(0)
        for (c, o), w in zip(d["keys"], x):
            self.assertTrue((w[~np.isnan(w)] <= o).all())
            self.assertEqual(w[-1], o)

    def test_lagged_arm_ends_one_quarter_before_the_origin(self):
        d, x = self.windows(1)
        for (c, o), w in zip(d["keys"], x):
            self.assertTrue((w[~np.isnan(w)] <= o - 1).all())
            if o - 1 >= 2000 * 4:
                self.assertEqual(w[-1], o - 1)

    def test_other_channels_and_samples_are_unchanged(self):
        panel = toy_panel()
        a = m.samples(panel, m.RATES + m.STRUCTURE + m.FLOWS)
        d, _ = self.windows(0)
        self.assertEqual(a["keys"], d["keys"])
        np.testing.assert_array_equal(a["x"], np.delete(d["x"], gdp.channel(), axis=2))
        np.testing.assert_array_equal(a["y"], d["y"])


class Masking(unittest.TestCase):
    def test_missing_series_is_masked_and_enters_as_zero(self):
        d = gdp.samples(gdp.augment(toy_panel(), {"AUT": {q: 1. + q % 3 for _, q in toy_panel()}}))
        col = np.array([k for k, (c, _) in enumerate(d["keys"]) if c == "COL"])
        g = gdp.channel()
        self.assertTrue(np.isnan(d["x"][col, :, g]).all())
        stats = m.fit_stats(d, np.arange(len(d["y"])))
        z, _ = m.design(d, col, stats)
        self.assertTrue((z[:, :, g] == 0).all())
        self.assertTrue((z[:, :, d["x"].shape[-1] + g] == 0).all())       # its mask indicator


class Placebo(unittest.TestCase):
    def test_permutation_has_no_fixed_points_and_is_fixed(self):
        names = list("ABCDEFG")
        p = gdp.derangement(names, seed=0)
        self.assertEqual(sorted(p.values()), names)
        self.assertTrue(all(k != v for k, v in p.items()))
        self.assertEqual(p, gdp.derangement(names, seed=0))


class LocalLinear(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.panel = toy_panel(n=40)
        for k in self.panel:
            self.panel[k]["une15"] = float(rng.normal(6, 1))

    def predictions(self, series, fn):
        d = gdp.samples(gdp.augment(self.panel, series))
        d["season"] = np.eye(4)[[o % 4 for _, o in d["keys"]]]
        n = len(d["y"])
        return fn(d, np.arange(n - 10), np.arange(n))

    def test_without_a_series_it_is_the_frozen_local_linear(self):
        np.testing.assert_allclose(self.predictions({}, gdp.local_linear),
                                   self.predictions({}, gdp.FROZEN_LOCAL_LINEAR), atol=1e-9)

    def test_without_the_channel_it_is_the_frozen_local_linear(self):
        d = m.samples(self.panel, m.RATES + m.STRUCTURE + m.FLOWS)
        d["season"] = np.eye(4)[[o % 4 for _, o in d["keys"]]]
        n = len(d["y"])
        np.testing.assert_array_equal(gdp.local_linear(d, np.arange(n - 10), np.arange(n)),
                                      gdp.FROZEN_LOCAL_LINEAR(d, np.arange(n - 10), np.arange(n)))

    def test_the_series_enters_the_fit(self):
        rng = np.random.default_rng(2)
        s = {c: {q: float(rng.normal()) for _, q in self.panel} for c in ("AUT", "COL")}
        a, b = self.predictions(s, gdp.local_linear), self.predictions({}, gdp.local_linear)
        self.assertGreater(np.nanmax(np.abs(a - b)), 1e-4)


class Rule(unittest.TestCase):
    def base(self):
        upper = {(a, h, u): .01 for a in "BC" for h in (1, 2, 3, 4) for u in ("quarter", "economy")}
        mae = {(a, h): {"A": .5, "B": .5, "C": .5, "D": .5}[a] for a in "ABCD" for h in (1, 2, 3, 4)}
        return upper, mae

    def test_passes_only_when_every_line_holds(self):
        upper, mae = self.base()
        self.assertFalse(gdp.decide(upper, mae)["worth"])
        for a in "BC":
            for u in ("quarter", "economy"):
                upper[a, 4, u] = -.01
        mae["B", 4], mae["C", 4] = .45, .46
        self.assertTrue(gdp.decide(upper, mae)["worth"])
        for key, value in ((("D", 4), .44), (("B", 2), .511), (("C", 3), .52)):
            bad = dict(mae)
            bad[key] = value
            self.assertFalse(gdp.decide(upper, bad)["worth"], key)
        self.assertFalse(gdp.decide(upper | {("C", 4, "economy"): 0.}, mae)["worth"])


if __name__ == "__main__":
    unittest.main()
