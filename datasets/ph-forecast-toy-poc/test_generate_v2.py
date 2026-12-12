"""Tests of the v2 generator: determinism, strict dissipation, null port, non-stationarity, nonlinearity."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

import generate as g
import generate_v2 as g2

HERE = Path(__file__).resolve().parent


def country(strong, seed=3):
    p = g2.country_p(np.random.default_rng(seed), strong)
    return p


class DissipationTest(unittest.TestCase):
    def test_pointwise_energy_balance_and_strict_dissipation(self):
        rng = np.random.default_rng(0)
        for strong in (False, True):
            tr = g2.Truth(country(strong), strong, drift=True, L=200)
            for _ in range(200):
                x, w, t = 1.5 * rng.standard_normal(3), rng.standard_normal(4), rng.uniform(0, 200)
                gr, diss, port = tr.energy_terms(x, w, t)
                dHdt = gr @ tr.f(x, w, t)
                self.assertAlmostEqual(dHdt, -diss + port.sum(), places=10)       # J term vanishes
                self.assertGreaterEqual(diss - g2.EPS * (gr @ gr), -1e-12)        # strict dissipation
                R, _ = tr.RG(x, t)
                self.assertGreaterEqual(np.linalg.eigvalsh(R).min(), g2.EPS - 1e-12)

    def test_trajectory_energy_closure_and_slack(self):
        for strong in (False, True):
            xs, w, power, meta = g2.simulate(np.random.default_rng(1), country(strong), 80, strong, True)
            self.assertGreaterEqual(meta["min_dissipation_slack"], -1e-12)
            self.assertLess(meta["energy_closure_max"], 0.05)   # trapezoid quadrature of -D + P vs dH
            self.assertTrue(np.isfinite(xs).all())

    def test_irrelevant_driver_has_exactly_zero_port(self):
        for strong in (False, True):
            tr = g2.Truth(country(strong), strong, drift=True, L=100)
            self.assertTrue((tr.RG(np.array([1.0, -0.5, 0.3]), 50.0)[1][:, 3] == 0.0).all())
            xs, w, power, _ = g2.simulate(np.random.default_rng(2), country(strong), 60, strong, True)
            self.assertTrue((power[:, 3] == 0.0).all())
            self.assertTrue((power[:, 0] > 0).all())


class StructureTest(unittest.TestCase):
    def test_mild_off_reproduces_v1(self):
        p = country(False, 5)
        a = g2.simulate(np.random.default_rng(9), p, 70, False, False)
        b = g.simulate_ph(np.random.default_rng(9), p, 70)
        self.assertTrue(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))

    def test_strong_energy_has_two_wells_and_state_dependent_R_G(self):
        p = country(True, 4)
        tr = g2.Truth(p, True, False, 100)
        xs = np.linspace(-2.5, 2.5, 2001)
        H = np.array([tr.H(np.array([v, 0.0, 0.0])) for v in xs])
        loc_min = [xs[i] for i in range(1, len(xs) - 1) if H[i] < H[i - 1] and H[i] < H[i + 1]]
        self.assertEqual(len(loc_min), 2)
        self.assertLess(loc_min[0], -0.5)
        self.assertGreater(loc_min[1], 0.5)
        self.assertGreater(H[len(xs) // 2], H[np.argmin(np.abs(xs - loc_min[1]))] + 0.1)   # barrier
        self.assertGreaterEqual(min(tr.H(np.random.default_rng(0).standard_normal(3) * 2) for _ in range(300)), 0.0)
        R_lo, G_lo = tr.RG(np.array([-2.0, -1.0, 0.0]), 0)
        R_hi, G_hi = tr.RG(np.array([2.0, 1.0, 0.0]), 0)
        self.assertGreater(np.trace(R_lo), np.trace(R_hi) + 1e-3)   # slower recovery at high unemployment
        self.assertGreater(np.linalg.norm(G_hi[:, 0]), np.linalg.norm(G_lo[:, 0]))

    def test_readout_is_asymmetric_in_strong(self):
        p = country(True, 4)
        f = lambda v: g2.readout(p, np.array([[v, 0.0, 0.0]]) / p["c"][0], True, "ph")[0]
        up, down = f(1.5) - f(0.0), f(0.0) - f(-1.5)      # convex readout: rises exceed declines
        self.assertGreater(up, 1.5 * down)
        mild = lambda v: g2.readout(p, np.array([[v, 0.0, 0.0]]) / p["c"][0], False, "ph")[0]
        self.assertAlmostEqual(mild(1.5) - mild(0.0), mild(0.0) - mild(-1.5), places=9)


class NonStationarityTest(unittest.TestCase):
    def test_drivers_shift_in_mean_and_volatility_only_when_on(self):
        L = 800
        shifts, ratios = {True: [], False: []}, {True: [], False: []}
        for ns in (True, False):
            for s in range(6):
                w, _ = g2.drivers(np.random.default_rng(100 + s), L, ns)
                w = w[g.BURN:]
                a, b = w[: int(0.5 * L)], w[int(0.75 * L):]
                shifts[ns].append(b.mean(0) - a.mean(0))
                ratios[ns].append(b.std(0) / a.std(0))
        on, off = np.abs(np.mean(shifts[True], 0)), np.abs(np.mean(shifts[False], 0))
        self.assertGreater(on[0], 0.7)        # driver 1 mean break +1.2
        self.assertGreater(on[1], 0.5)        # driver 2 mean break -0.8
        self.assertLess(off.max(), 0.35)
        self.assertGreater(np.mean(ratios[True]), 1.3)
        self.assertLess(np.mean(ratios[False]), 1.2)

    def test_recession_shock_inside_late_sample_and_port_drift(self):
        _, _, _, meta = g2.simulate(np.random.default_rng(4), country(False), 150, False, True)
        _, w_meta = g2.drivers(np.random.default_rng(4), 150, True)
        self.assertTrue(any(m >= 0.65 * 150 - 1 for m in w_meta["recession_months"]))
        tr = g2.Truth(country(False), False, True, 150)
        g_early = np.linalg.norm(tr.RG(np.zeros(3), 0)[1][:, 1])
        g_late = np.linalg.norm(tr.RG(np.zeros(3), 150)[1][:, 1])
        self.assertAlmostEqual(g_late / g_early, 1.0 + g2.NS["drift_amp"], places=9)


class DeterminismTest(unittest.TestCase):
    def test_same_seed_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            outs = []
            for tag in "ab":
                d = Path(tmp) / tag
                r = subprocess.run([sys.executable, "-B", str(HERE / "generate_v2.py"), "--seed", "11", "--output", str(d)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                outs.append(d)
            names = sorted(p.name for p in outs[0].iterdir())
            self.assertIn("TOY_v2.md", names)
            self.assertIn("strong_on_panel.csv", names)
            for n in names:
                self.assertEqual((outs[0] / n).read_bytes(), (outs[1] / n).read_bytes(), n)


if __name__ == "__main__":
    unittest.main()
