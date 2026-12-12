"""v3 model tests: device/dtype agnosticism, adaptive substeps, K+1 (placebo) drivers, unchanged defaults."""
import unittest

import torch

import models as mo


def make(kind="ph", seed=0, **kw):
    torch.manual_seed(seed)
    width = (16, 16) if kind == "b" else 16
    return mo.Forecaster(kind, width, **kw)


class DefaultsUnchangedTest(unittest.TestCase):
    def test_default_parameter_counts_and_init_are_the_v1_v2_ones(self):
        self.assertEqual([make(k).n_params() for k in ("ph", "a", "b")], [1214, 1041, 973])
        net = make("ph")
        s = float(sum(p.detach().double().sum() for p in net.parameters()))
        self.assertAlmostEqual(s, -4.604950919296815, places=9)
        self.assertFalse(net.adaptive)


class DeviceAgnosticTest(unittest.TestCase):
    def _inputs(self, net, B=5, T=3, K=mo.K):
        x0 = torch.randn(B, mo.D, dtype=next(net.parameters()).dtype)
        return x0, torch.randn(B, T, K, dtype=x0.dtype)

    def _forward(self, net, inputs=None):
        x0, w = inputs or self._inputs(net)
        states, pi, diag = net.rollout(x0, w, collect=True) if net.kind == "ph" else (*net.rollout(x0, w), None)
        return states

    def test_forward_does_not_depend_on_the_default_device(self):
        # a factory call without device=/dtype= would land on the (meta) default device and break the matmuls
        for kind in ("ph", "a", "b"):
            net = make(kind)
            inputs = self._inputs(net)
            with torch.device("meta"):
                states = self._forward(net, inputs)
            self.assertEqual(states.device.type, "cpu")
            self.assertTrue(torch.isfinite(states).all())

    def test_bounds_and_hamiltonian_follow_the_parameters(self):
        net = make("ph")
        with torch.device("meta"):
            b = net.core.bounds(1.0)
        self.assertTrue(b["radius"] > 0)
        self.assertEqual(make("b").core.H(torch.randn(4, mo.D)).device.type, "cpu")

    def test_float32_model_runs(self):
        for kind in ("ph", "a", "b"):
            net = make(kind).float()
            states = self._forward(net)
            self.assertEqual(states.dtype, torch.float32)
            self.assertTrue(torch.isfinite(states).all())


class AdaptiveSubstepsTest(unittest.TestCase):
    def _stiff(self, adaptive, S=2):
        net = make("ph", S=S, adaptive=adaptive)
        with torch.no_grad():
            b = net.core.l2.bias
            b[mo.D * mo.D: 2 * mo.D * mo.D].copy_((4.0 * torch.eye(mo.D)).reshape(-1))   # L large: stiff dissipation
        return net

    def test_stiff_month_raises_S_and_improves_contraction(self):
        x0 = torch.randn(8, mo.D)
        w = torch.randn(8, 3, mo.K)
        fixed = self._stiff(False)
        _, _, d_fixed = fixed.rollout(x0, w, collect=True)
        ad = self._stiff(True)
        _, _, d_ad = ad.rollout(x0, w, collect=True)
        self.assertTrue(max(d["ratio"] for d in d_fixed if d["ratio"] == d["ratio"]) > 0.5 or min(d["conv"] for d in d_fixed) < 1)
        self.assertGreater(max(ad.s_used), 2)
        self.assertEqual(len(ad.s_used), 3)
        self.assertTrue(all(s in (2, 4, 8, 16) for s in ad.s_used))
        self.assertEqual([d["S"] for d in d_ad], ad.s_used)
        self.assertLess(max(d["ratio"] for d in d_ad if d["ratio"] == d["ratio"]), 0.5)
        self.assertEqual(min(d["conv"] for d in d_ad), 1.0)

    def test_well_conditioned_model_keeps_S_and_matches_fixed(self):
        x0 = torch.randn(8, mo.D)
        w = torch.randn(8, 4, mo.K)
        a = make("ph", S=2, adaptive=True)
        f = make("ph", S=2)
        sa, _ = a.rollout(x0, w)
        sf, _ = f.rollout(x0, w)
        self.assertEqual(a.s_used, [2, 2, 2, 2])
        self.assertTrue(torch.equal(sa, sf))

    def test_cap_is_16(self):
        net = self._stiff(True)
        with torch.no_grad():
            net.core.l2.bias[mo.D * mo.D: 2 * mo.D * mo.D].copy_((40.0 * torch.eye(mo.D)).reshape(-1))
        net.rollout(torch.randn(4, mo.D), torch.randn(4, 1, mo.K))
        self.assertEqual(net.s_used, [16])


class PlaceboDriverTest(unittest.TestCase):
    def test_every_arm_takes_k_plus_one_drivers(self):
        for kind in ("ph", "a", "b"):
            net = make(kind, n_drivers=mo.K + 1)
            x0 = torch.randn(6, mo.D)
            w = torch.randn(6, 4, mo.K + 1)
            if kind == "ph":
                states, pi, _ = net.rollout(x0, w, collect=True)
                self.assertEqual(tuple(pi.shape), (6, 4, mo.K + 1))
                self.assertTrue((pi >= 0).all())
            else:
                states, _ = net.rollout(x0, w)
            self.assertEqual(tuple(states.shape), (6, 4, mo.D))

    def test_placebo_with_zero_driver_has_zero_power(self):
        net = make("ph", n_drivers=mo.K + 1)
        w = torch.randn(6, 4, mo.K + 1)
        w[..., -1] = 0.0
        _, pi, _ = net.rollout(torch.randn(6, mo.D), w, collect=True)
        self.assertTrue((pi[..., -1] == 0).all())

    def test_extra_observed_channel_widens_the_encoder_input(self):
        net = make("ph", n_drivers=mo.K + 1, n_extra_obs=1)
        hy = torch.randn(3, mo.HIST)
        hw = torch.randn(3, mo.HIST, mo.K + 2)       # K+1 drivers + 1 observed channel
        self.assertEqual(tuple(net.encode(hy, hw).shape), (3, mo.D))


if __name__ == "__main__":
    unittest.main()
