"""Debug-invariant tests for the port-Hamiltonian toy proof of concept (S4).

Run with: .venv/bin/python -m unittest discover -s . -p 'test_*.py' -v
"""
import itertools
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

import evaluate as ev
import models as mo

HERE = Path(__file__).resolve().parent


def make_ph(seed=0, **kw):
    torch.manual_seed(seed)
    return mo.Forecaster("ph", width=16, **kw)


class StructureTest(unittest.TestCase):
    def test_J_is_skew_symmetric_and_R_dominates_eps(self):
        net = make_ph()
        core = net.core
        x = torch.randn(32, mo.D)
        J, R, G = core.mats(x)
        self.assertLess((J + J.transpose(-1, -2)).abs().max().item(), 1e-14)
        eig = torch.linalg.eigvalsh(R - core.eps * torch.eye(mo.D))
        self.assertGreaterEqual(eig.min().item(), -1e-12)
        self.assertEqual(G.shape, (32, mo.D, mo.K))

    def test_analytic_grad_psi_matches_autograd(self):
        core = make_ph().core
        x = torch.randn(8, mo.D, requires_grad=True)
        g_auto = torch.autograd.grad(core.H(x).sum(), x)[0]
        self.assertLess((g_auto - core.gradH(x)).abs().max().item(), 1e-12)

    def test_discrete_energy_balance_matches_residual(self):
        net = make_ph(S=1)
        core = net.core
        core.tol = 1e-11
        x = torch.randn(16, mo.D)
        w = torch.randn(16, mo.K)
        with torch.no_grad():
            xn, aux = core.substep(x, w, 1.0, collect=True)
        # dH - h(-D+P) == gbar' r exactly (J term vanishes), r = solver step residual
        lhs = aux["balance_err"]
        rhs = aux["gbar_dot_r"]
        self.assertLess((lhs - rhs).abs().max().item(), 1e-12)
        self.assertLess(aux["res_norm"].max().item(), 1e-9)
        self.assertLess(lhs.abs().max().item(), 1e-9)
        # powers sum with dissipation to the energy change
        dH = core.H(xn) - core.H(x)
        self.assertLess(
            (dH - (-aux["diss"] + aux["power"].sum(-1))).abs().max().item(), 1e-9)

    def test_fallback_branch_triggers_and_is_finite(self):
        net = make_ph(S=1)
        core = net.core
        x = torch.randn(4, mo.D)
        w = torch.randn(4, mo.K)
        with torch.no_grad():
            # a vanishing substep makes ||dx|| ~ 1e-9 < rho = 1e-6: the natural trigger
            xn, aux = core.substep(x, w, 1e-9, collect=True)
        self.assertTrue(torch.isfinite(xn).all())
        self.assertTrue(aux["fallback"].any())
        self.assertTrue(torch.isfinite(aux["balance_err"]).all())
        # a huge threshold forces the fallback everywhere on generic inputs
        core.rho = 1e6
        x = torch.randn(4, mo.D)
        with torch.no_grad():
            xn, aux = core.substep(x, torch.randn(4, mo.K), 1.0, collect=True)
        self.assertTrue(aux["fallback"].all())
        self.assertTrue(torch.isfinite(xn).all())

    def test_ultimate_boundedness_under_bounded_input(self):
        net = make_ph(seed=3, S=2)
        core = net.core
        W = 3.0
        T = 600
        rng = np.random.default_rng(1)
        w = torch.tensor(rng.uniform(-W, W, (1, T, mo.K)) / np.sqrt(mo.K))
        x0 = 4.0 * torch.randn(1, mo.D)
        with torch.no_grad():
            states, _ = net.rollout(x0, w)
            H = core.H(states[0])
        b = core.bounds(W)
        self.assertTrue(torch.isfinite(states).all())
        Hmax_ball = b["H_ball"]
        self.assertLessEqual(H[T // 2:].max().item(), Hmax_ball + 1e-9)
        self.assertLess(states[0, T // 2:].norm(dim=-1).max().item(), 50.0)

    def test_param_counts_match_within_five_percent(self):
        arms = mo.build_matched_arms()
        n = {k: v.n_params() for k, v in arms.items()}
        ref = n["ph"]
        for k, v in n.items():
            self.assertLessEqual(abs(v - ref) / ref, 0.05, (k, n))

    def test_spectral_norm_f_is_one_lipschitz_and_kappa_exceeds_one(self):
        net = mo.Forecaster("b", width=(16, 8))
        self.assertGreater(net.core.kappa().item(), 1.0)
        for layer in net.core.f_layers:
            self.assertLessEqual(torch.linalg.matrix_norm(layer.weight_sn(), 2).item(), 1.0 + 1e-9)


class ShapleyTest(unittest.TestCase):
    def test_efficiency_on_random_game(self):
        rng = np.random.default_rng(0)
        vals = {m: rng.normal(size=5) for m in range(16)}
        phi = ev.exact_shapley(lambda m: vals[m], 4)
        self.assertLess(np.abs(phi.sum(0) - (vals[15] - vals[0])).max(), 1e-12)

    def test_symmetry_and_null_player(self):
        # driver 3 is null; drivers 0 and 1 symmetric
        def v(m):
            return float(((m & 1) > 0) + ((m & 2) > 0) + 0.5 * ((m & 1) > 0) * ((m & 2) > 0))
        phi = ev.exact_shapley(lambda m: np.array([v(m)]), 4)
        self.assertAlmostEqual(phi[3, 0], 0.0, places=12)
        self.assertAlmostEqual(phi[0, 0], phi[1, 0], places=12)

    def test_efficiency_on_pH_model(self):
        net = make_ph(seed=5)
        hy = torch.randn(3, mo.HIST)
        hw = torch.randn(3, mo.HIST, mo.K)
        wl = torch.randn(3, mo.K)
        v = ev.coalition_values([net], hy, hw, wl)
        phi = ev.exact_shapley(lambda m: v[m], mo.K)
        self.assertLess(np.abs(phi.sum(0) - (v[15] - v[0])).max(), 1e-10)


class GeneratorTest(unittest.TestCase):
    def test_same_seed_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            outs = []
            for tag in "ab":
                d = Path(tmp) / tag
                r = subprocess.run([sys.executable, "-B", str(HERE / "generate.py"),
                                    "--seed", "7", "--output", str(d)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                outs.append(d)
            names = sorted(p.name for p in outs[0].iterdir())
            self.assertIn("ph_panel.csv", names)
            self.assertIn("TOY.md", names)
            for n in names:
                self.assertEqual((outs[0] / n).read_bytes(), (outs[1] / n).read_bytes(), n)

    def test_ground_truth_port_structure(self):
        import generate as g
        self.assertEqual(g.PORT_NORMS[3], 0.0)
        self.assertEqual(sorted(g.PORT_NORMS[:3], reverse=True), g.PORT_NORMS[:3])
        self.assertEqual(len(set(g.PORT_NORMS)), 4)
        self.assertEqual(min(g.LENGTHS), 78)
        self.assertEqual(max(g.LENGTHS), 243)


class ACITest(unittest.TestCase):
    def test_coverage_near_nominal_on_exchangeable_series(self):
        rng = np.random.default_rng(0)
        n = 6000
        y = rng.normal(size=n)
        items = dict(issue=np.arange(n, dtype=float), resolve=np.arange(n, dtype=float) + 0.5,
                     y=y, mu=np.zeros(n), sig=np.ones(n))
        for a in (0.2, 0.05):
            out = ev.aci_run(items, alpha_star=a, gamma=0.01, window=500)
            miss = out["miss"][500:].mean()
            self.assertLess(abs(miss - a), 0.02, (a, miss))

    def test_unclipped_alpha_gives_inf_and_empty(self):
        # constant scores below the target -> alpha drifts <= 0 -> whole line
        n = 200
        y = np.full(n, 10.0)
        items = dict(issue=np.arange(n, dtype=float), resolve=np.arange(n, dtype=float) + 0.5,
                     y=y, mu=np.zeros(n), sig=np.ones(n))
        out = ev.aci_run(items, alpha_star=0.05, gamma=0.5, window=50)
        self.assertTrue((out["kind"] == "inf_memory").any() or (out["kind"] == "inf_alpha").any())
        items["y"] = np.zeros(n)
        out = ev.aci_run(items, alpha_star=0.05, gamma=0.5, window=50)
        self.assertTrue((out["kind"] == "empty").any())


if __name__ == "__main__":
    unittest.main()
