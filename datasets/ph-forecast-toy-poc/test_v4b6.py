"""Nonlinear projection, physical-label and paired-control checks."""
import unittest

import numpy as np
import torch

import evaluate_v4b6 as v


class NonlinearPilot(unittest.TestCase):
    def test_permuted_inputs_preserve_the_physical_game(self):
        main, swap, rot = [v.Plant(a, 99) for a in v.ARMS]
        self.assertAlmostEqual(np.linalg.norm(main.ports[1]), np.linalg.norm(rot.ports[1]))
        self.assertGreater(rot.alignment(), main.alignment())
        data, x, order = v.generate(main, 211, 8)
        other, x2, labels = v.generate(swap, 211, 8)
        torch.testing.assert_close(data[2], other[2])
        torch.testing.assert_close(data[1][:, swap.slots], other[1])
        np.testing.assert_array_equal(order, labels)
        ref, bounds = v.reference(main, x, data[1], order)
        for net, start, sample in [(main, x, data), (swap, x2, other)]:
            phi, interval, forecast = v.game(net, start, sample[1], labels)
            np.testing.assert_allclose(phi, ref, rtol=0, atol=1e-8)
            np.testing.assert_allclose(interval, bounds, rtol=0, atol=1e-8)
            np.testing.assert_allclose(forecast, sample[2][:, [0, 5, 11]], rtol=0, atol=1e-8)
        np.testing.assert_allclose(ref[order == 3], 0, atol=1e-8)
        # A constant port times elapsed time is no longer the direct contribution.
        linear = v.old.direct_formula(main.ports, data[1], order)
        self.assertGreater(np.max(abs(ref[..., 3]-linear)), 1e-3)

    def test_neural_readout_and_ports_train_without_latent_targets(self):
        torch.manual_seed(77)
        student = v.Student('swap')
        (history, w, y), _, _ = v.generate(v.Plant('swap'), 333, 7)
        self.assertEqual(history.shape, (7, 30))
        prediction = v.predict(student, history, w, 6)
        (prediction-y[:, :6]).square().mean().backward()
        for p in student.parameters():
            self.assertTrue(torch.isfinite(p.grad).all())
            self.assertGreater(float(p.grad.abs().max()), 0)
        z = torch.ones(2, 2)
        z[1] *= -1
        self.assertFalse(torch.allclose(*student.fields(z, torch.ones(2, 4))[2]))
        torch.testing.assert_close(v.gradient(student, z, z), v.gradient(student, z, z+1e-14))

    def test_eligibility_conflicts_and_equal_budget(self):
        fitted = np.array([[.3, -.3, .4, .005], [.4, -.4, -.2, .1]])
        eligible = np.array([False, True, True, True])
        stats = v.diagnose(eligible, fitted, np.array([.1, -.2, .6, .2]), np.ones(4))
        self.assertEqual((stats['conflict'], stats['dead_zone'], stats['released']), (1, 1, 1))
        self.assertEqual(stats['eligible'], 3)
        self.assertEqual(stats['correct'], 1)
