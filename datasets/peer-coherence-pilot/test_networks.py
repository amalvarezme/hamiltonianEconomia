"""Public-interface checks for the standalone neural pilot."""

import unittest

import numpy as np
import torch

from networks import fit_predict, reconcile


class ProjectionTests(unittest.TestCase):
    def test_fixed_points_and_box_constraint(self):
        coherent = np.array([[0, 0, 100], [100, 100, 0], [61, 48.8, 20]])
        np.testing.assert_allclose(reconcile(coherent), coherent, rtol=0, atol=1e-10)
        np.testing.assert_allclose(reconcile([[110, 115, -5]]), [[100, 100, 0]])
        self.assertEqual(reconcile(np.empty((0, 3))).shape, (0, 3))

    def test_projection_minimizes_distance_over_all_three_rates(self):
        rng = np.random.default_rng(144)
        rates = np.vstack(([60, 50, 30], rng.uniform(-30, 130, (64, 3))))
        projected = reconcile(rates)
        self.assertTrue(np.all((0 <= projected) & (projected <= 100)))
        np.testing.assert_allclose(
            projected[:, 1], projected[:, 0] * (1 - projected[:, 2] / 100),
            rtol=0, atol=1e-12,
        )

        # Independent two-dimensional feasible grid, including box edges.
        p, u = np.meshgrid(np.linspace(0, 100, 251), np.linspace(0, 100, 251))
        grid = np.column_stack((p.ravel(), (p * (1 - u / 100)).ravel(), u.ravel()))
        for raw, actual in zip(rates, projected):
            grid_loss = np.min(np.sum((grid - raw) ** 2, axis=1))
            self.assertLessEqual(np.sum((actual - raw) ** 2), grid_loss + 1e-8)

        e_only = np.array([60, 42, 30])
        self.assertLess(np.sum((projected[0] - rates[0]) ** 2),
                        np.sum((e_only - rates[0]) ** 2))
        p, e, u = projected[0]
        # Gradient along both intrinsic coordinates of this interior solution.
        self.assertAlmostEqual(p - 60 + (e - 50) * (1 - u / 100), 0, places=8)
        self.assertAlmostEqual(u - 30 - (e - 50) * p / 100, 0, places=8)


class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.threads = torch.get_num_threads()
        torch.set_num_threads(1)
        rng = np.random.default_rng(314)
        cls.x = rng.normal([60, 51, 12], [5, 6, 3], (42, 8, 3))
        cls.y = cls.x[:, -1] + [2, 1, -0.5]
        cls.w = np.arange(1, 25, dtype=float) / 300
        cls.vw = np.arange(1, 11, dtype=float) / 55

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.threads)

    def fit(self, kind, arm, *, seed=802, epochs=5, penalty=1, y=None, test_x=None):
        return fit_predict(
            kind, arm, seed, self.x[:24], self.y[:24] if y is None else y, self.w,
            self.x[24:34], self.y[24:34], self.vw,
            self.x[34:] if test_x is None else test_x, epochs, penalty,
        )

    def test_reproducible_free_forecasts_use_the_ordered_eight_quarters(self):
        different_order = self.x[34:].copy()
        different_order[:, :-1] = different_order[:, :-1][:, ::-1]
        for kind in ("GRU", "Transformer"):
            with self.subTest(kind=kind):
                pred, hist = self.fit(kind, "C0")
                same, same_hist = self.fit(kind, "C0")
                other_seed, _ = self.fit(kind, "C0", seed=805)
                reordered, reordered_hist = self.fit(kind, "C0", test_x=different_order)
                self.assertEqual(pred.shape, (8, 3))
                self.assertEqual(pred.dtype, np.float64)
                self.assertTrue(np.all(np.isfinite(pred)))
                self.assertTrue(np.all((0 <= pred) & (pred <= 100)))
                np.testing.assert_array_equal(pred, same)
                self.assertEqual(hist, same_hist)
                self.assertEqual(hist, reordered_hist)
                self.assertGreater(np.max(np.abs(pred - other_seed)), 1e-5)
                self.assertGreater(np.max(np.abs(pred - reordered)), 1e-5)

    def test_selection_uses_weighted_supervised_validation_and_restores_checkpoint(self):
        for kind in ("GRU", "Transformer"):
            with self.subTest(kind=kind):
                val, hist = self.fit(kind, "C2", epochs=16, test_x=self.x[24:34])
                self.assertEqual([row["epoch"] for row in hist], list(range(1, 17)))
                best = min(hist, key=lambda row: row["val_loss"])
                self.assertEqual([row for row in hist if row["selected"]], [best])
                self.assertAlmostEqual(
                    best["val_loss"], self.vw @ np.mean((val - self.y[24:34]) ** 2, axis=1),
                    places=4,
                )
                replay, _ = self.fit(kind, "C2", epochs=best["epoch"], test_x=self.x[24:34])
                np.testing.assert_array_equal(val, replay)

    def test_coherence_arms_apply_penalty_or_exact_constraint_without_dropping_targets(self):
        for kind in ("GRU", "Transformer"):
            with self.subTest(kind=kind):
                free, free_hist = self.fit(kind, "C0", epochs=1)
                soft_zero, zero_hist = self.fit(kind, "C2", epochs=1, penalty=0)
                soft, soft_hist = self.fit(kind, "C2", epochs=1)
                exact, _ = self.fit(kind, "C3", epochs=1)
                np.testing.assert_array_equal(free, soft_zero)
                self.assertEqual(free_hist, zero_hist)
                self.assertGreater(soft_hist[0]["loss"], free_hist[0]["loss"])
                self.assertFalse(np.allclose(free, soft))
                self.assertGreater(np.max(np.abs(free[:, 1] - free[:, 0] *
                                                 (1 - free[:, 2] / 100))), 0.1)
                np.testing.assert_allclose(
                    exact[:, 1], exact[:, 0] * (1 - exact[:, 2] / 100), rtol=0, atol=1e-12,
                )
                for coordinate in range(3):
                    y = self.y[:24].copy()
                    y[:, coordinate] += 20
                    changed, _ = self.fit(kind, "C3", epochs=1, y=y)
                    self.assertFalse(np.allclose(exact, changed))


if __name__ == "__main__":
    unittest.main()
