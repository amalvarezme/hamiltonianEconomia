import unittest

import numpy as np

import latent


class LatentTests(unittest.TestCase):
    def test_backward_equals_forward_with_distinct_retention(self):
        stock = np.array([[30., 10.]])
        path = np.zeros((1, 6, 5))
        path[..., :2] = [.9, .5]
        path[0, (2, 3, 5), (3, 3, 4)] = [8, 120, 3]
        expected = [[30 / 64 + 1 + 3, 40 / 64 + 1 + 3]]
        np.testing.assert_allclose(latent.backward(stock, path, path), expected)
        np.testing.assert_allclose(latent.forward(stock, path, path), expected)

    def test_identical_onset_history_cannot_reveal_regime(self):
        stable, shock = [latent.simulate(17, 4, shock=s) for s in (False, True)]
        k = np.flatnonzero(latent.ORIGINS == 48).item()
        for a, b in zip(latent.origin_inputs(stable), latent.origin_inputs(shock)):
            np.testing.assert_array_equal(a[:, k], b[:, k])
        self.assertFalse(np.array_equal(stable["q"][:, 48], shock["q"][:, 48]))

    def test_forecast_inputs_do_not_read_truth_or_future_auxiliary_rows(self):
        d = latent.simulate(72, 4)
        before = latent.origin_inputs(d)
        d["truth"][:] = -17
        d["q"][:] = .03
        d["entry"][:] = 555
        d["matched"][:, 12:] = 0
        d["sampled_entries"][:, 12:] = 999
        for a, b in zip(before, latent.origin_inputs(d)):
            np.testing.assert_array_equal(a[:, 0], b[:, 0])

    def test_joint_paths_preserve_cross_step_and_rate_association(self):
        residual = np.zeros((2, 6, 5))
        residual[0, 0, 1] = .02
        residual[0, 4, 4] = -1
        residual[1] = -residual[0]
        mean = np.tile([.7, .8, 10, 2, 3], (1, 6, 1))
        paths = latent.joint_paths(mean, residual)
        self.assertEqual(paths.shape, (1, 2, 6, 5))
        np.testing.assert_allclose(paths[0] - mean[0], residual)

    def test_evaluate_bootstraps_paired_width_and_score(self):
        y = np.full((4, len(latent.ORIGINS)), 5.)
        bank = {}
        for tag in ("stable", "stress"):
            for seed in latent.gate.neural.SEEDS:
                for variant in ("raw", "cal"):
                    for arm in latent.ARMS:
                        radius = 2. if arm == "fixed-joint" else 1.
                        bank[f"{tag}-{seed}-{variant}-{arm}"] = np.stack((y-radius, y, y+radius), -1)
        _, _, paired = latent.evaluate(bank, {"stable": y, "stress": y})
        row = paired["stable:fixed-joint:fixed-stat"]
        self.assertEqual(row["coverage"], [0., 0., 0.])
        self.assertEqual(row["width"], [2., 2., 2.])
        self.assertEqual(row["score"], [2., 2., 2.])


if __name__ == "__main__":
    unittest.main()
