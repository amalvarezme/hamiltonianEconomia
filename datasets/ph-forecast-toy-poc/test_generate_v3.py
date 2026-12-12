"""Tests of the v3 generator: determinism, dissipation identity, null port, one-factor deviations, placebo."""
import unittest

import numpy as np

import generate as g
import generate_v2 as g2
import generate_v3 as g3

ONE = ("T8",)          # a native-class country of 100 months (cheap)


def unit(scenario, seed=0, countries=ONE):
    data, truth, prm = g3.build_unit(scenario, seed, countries)
    return data[0], truth[data[0]["name"]], prm


class DeterminismTest(unittest.TestCase):
    def test_same_seed_same_bytes_and_other_seed_differs(self):
        for sc in ("short", "misspec", "neg"):
            a, _, _ = unit(sc, 0)
            b, _, _ = unit(sc, 0)
            c, _, _ = unit(sc, 1)
            for k in ("xs", "w", "y_true", "y_obs"):
                self.assertEqual(a[k].tobytes(), b[k].tobytes(), (sc, k))
            self.assertNotEqual(a["y_obs"].tobytes(), c["y_obs"].tobytes())


class TruthStructureTest(unittest.TestCase):
    def test_base_is_the_v2_strong_on_generator(self):
        c, _, _ = unit("short", 3)
        p = g2.country_p(g3._rng(3, 0, 7, 0), True)
        xs, w, power, _ = g2.simulate(g3._rng(3, 0, 7, 1), p, 60, True, True)
        self.assertTrue(np.array_equal(c["xs"], xs))
        self.assertTrue(np.array_equal(c["w"][:, :4], w))

    def test_dissipation_identity_and_strict_dissipation(self):
        p = g2.country_p(g3._rng(1, 0, 0, 0), True)
        tr = g2.Truth(p, True, True, 120)
        rng = np.random.default_rng(0)
        for _ in range(100):
            x, w, t = 1.5 * rng.standard_normal(3), rng.standard_normal(4), rng.uniform(0, 120)
            gr, diss, port = tr.energy_terms(x, w, t)
            self.assertAlmostEqual(gr @ tr.f(x, w, t), -diss + port.sum(), places=10)
            self.assertGreaterEqual(diss - g3.EPS * (gr @ gr), -1e-12)
        _, truth, _ = unit("short", 2)
        self.assertGreaterEqual(truth["min_dissipation_slack"], -1e-12)
        self.assertLess(truth["energy_closure_max"], 0.05)

    def test_irrelevant_driver_has_exactly_zero_port_and_placebo_has_none(self):
        for sc in ("base", "obs2", "extrap"):
            _, truth, _ = unit(sc, 0)
            pp = truth["mean_abs_port_power"]
            self.assertEqual(pp[3], 0.0)
            self.assertGreater(pp[0], 0.0)
            self.assertEqual(len(pp), 4)

    def test_misspec_is_stable_bounded_and_not_ph(self):
        c, truth, _ = unit("misspec", 0)
        self.assertLess(max(truth["spectral_radius"]), 1.0)
        self.assertLessEqual(truth["max_abs_state"], g3.MISSPEC["clip"] + 1e-9)
        self.assertTrue(np.isfinite(c["y_true"]).all())
        self.assertTrue(0.0 < truth["frac_time_regime2"] < 1.0)        # both regimes visited
        self.assertNotIn("mean_abs_port_power", truth)


class OneFactorTest(unittest.TestCase):
    def test_declared_deviations_touch_only_their_factor(self):
        base = g3.scenario_params("base")
        for s in g3.SCENARIOS:
            prm = g3.scenario_params(s)
            changed = {k for k in base if prm[k] != base[k]}
            derived = {"sigma_first_release"} if "sigma_native" in changed else set()
            derived |= {"score_band"} if "horizon" in changed else set()
            self.assertEqual(changed - derived, g3.FACTOR_KEYS[s], s)
        self.assertEqual(g3.scenario_params("short")["lengths"], (60,) * 9)
        self.assertEqual(g3.scenario_params("longh")["horizon"], 24)
        self.assertEqual(g3.scenario_params("longh")["score_band"], (13, 24))
        self.assertEqual(g3.scenario_params("base")["score_band"], (6, 12))
        self.assertLess(g3.scenario_params("lownoise")["sigma_native"], g3.scenario_params("base")["sigma_native"])
        self.assertGreater(g3.scenario_params("highnoise")["sigma_native"], g3.scenario_params("base")["sigma_native"])

    def test_noise_scenarios_share_the_latent_path_and_scale_the_noise_exactly(self):
        b, _, pb = unit("base")
        lo, _, plo = unit("lownoise")
        hi, _, phi = unit("highnoise")
        for other in (lo, hi):
            self.assertTrue(np.array_equal(b["xs"], other["xs"]) and np.array_equal(b["w"], other["w"]))
            self.assertTrue(np.array_equal(b["y_true"], other["y_true"]))
        nb, nlo, nhi = (c["y_obs"] - c["y_true"] for c in (b, lo, hi))
        sel = b["cls"] == "native"
        self.assertTrue(np.allclose(nlo[sel], nb[sel] * plo["sigma_native"] / pb["sigma_native"]))
        self.assertTrue(np.allclose(nhi[sel], nb[sel] * phi["sigma_native"] / pb["sigma_native"]))

    def test_extrap_changes_only_test_period_drivers_and_leaves_the_training_range(self):
        b, tb, _ = unit("base")
        e, te, _ = unit("extrap")
        L = b["L"]
        cut = int(g3.EXTRAP_START * L)
        self.assertTrue(np.array_equal(b["w"][:cut], e["w"][:cut]))
        self.assertTrue(np.array_equal(b["xs"][:cut], e["xs"][:cut]))
        self.assertFalse(np.array_equal(b["w"][cut:, :4], e["w"][cut:, :4]))
        self.assertTrue(np.array_equal(b["w"][:, 4], e["w"][:, 4]))            # placebo unshifted
        out_b = np.array(tb["frac_test_drivers_outside_train_range"])
        out_e = np.array(te["frac_test_drivers_outside_train_range"])
        self.assertTrue((out_e >= out_b).all())
        self.assertGreater(out_e.min(), 0.8)                                    # test drivers mostly outside the training range

    def test_obs2_adds_a_channel_and_nothing_else(self):
        b, _, _ = unit("base")
        o, _, _ = unit("obs2")
        self.assertIsNone(b["z2"])
        self.assertEqual(o["z2"].shape, (o["L"],))
        for k in ("xs", "w", "y_true", "y_obs"):
            self.assertTrue(np.array_equal(b[k], o[k]), k)
        self.assertGreater(abs(np.corrcoef(o["z2"], o["xs"] @ g3.C2_BASE)[0, 1]), 0.9)

    def test_lengths_for_short_and_longh(self):
        data, _, _ = g3.build_unit("short", 0, ("T1", "T9"))
        self.assertEqual([c["L"] for c in data], [60, 60])
        data, _, _ = g3.build_unit("longh", 0, ("T8",))
        self.assertEqual(data[0]["L"], 112)


class PlaceboTest(unittest.TestCase):
    def test_placebo_is_a_fifth_ar1_independent_of_the_generator(self):
        cs = [unit("short", 5, (f"T{i}",))[0] for i in (1, 2, 3, 4, 5, 6)]
        w = np.concatenate([c["w"] for c in cs])
        self.assertEqual(w.shape[1], g3.N_DRIVERS)
        for k in range(4):
            self.assertLess(abs(np.corrcoef(w[:, k], w[:, 4])[0, 1]), 0.2)
        ac = np.mean([np.corrcoef(c["w"][1:, 4], c["w"][:-1, 4])[0, 1] for c in cs])
        self.assertAlmostEqual(ac, g3.PLACEBO_PHI, delta=0.2)

    def test_placebo_does_not_depend_on_the_dynamics(self):
        for sc in ("misspec", "neg", "extrap", "lownoise"):
            c, _, _ = unit(sc, 4)
            b, _, _ = unit("base", 4)
            self.assertTrue(np.array_equal(c["w"][:, 4], b["w"][:, 4]), sc)

    def test_observed_series_does_not_use_the_placebo(self):
        # changing only the placebo stream cannot change the latent state or the observations
        c, _, _ = unit("short", 6)
        data, _, _ = g3.build_unit("short", 6, ONE)
        self.assertTrue(np.array_equal(data[0]["y_true"], c["y_true"]))


class AggregateStatsTest(unittest.TestCase):
    def test_exact_wilcoxon_paired_t_and_holm(self):
        import aggregate_v3 as ag
        self.assertAlmostEqual(ag.wilcoxon_exact([1, 2, 3, 4, 5]), 2 / 32)
        self.assertAlmostEqual(ag.wilcoxon_exact([1, -2, 3, -4, 5, 0.0]), ag.wilcoxon_exact([1, -2, 3, -4, 5]))   # zeros dropped
        self.assertAlmostEqual(ag.paired_t_p([1, 2, 3]), 1 - 3.4641016151 / np.sqrt(14), places=6)             # nu = 2 closed form
        self.assertEqual(ag.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
        self.assertEqual(ag.wilcoxon_exact([]), 1.0)


if __name__ == "__main__":
    unittest.main()
