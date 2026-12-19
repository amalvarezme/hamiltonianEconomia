"""Regression checks for the r07 three-arm synthetic pilot."""
import unittest

import numpy as np
import torch

import evaluate_v4b as v


class NeuralPilot(unittest.TestCase):
    def test_paired_cores_start_equal_but_only_one_learns_energy(self):
        torch.manual_seed(5)
        fixed, known, learned = v.cores()
        x = torch.randn(10, 3)
        w = torch.randn(10, 4)
        self.assertFalse(any(p.requires_grad for p in fixed.parameters()))
        self.assertTrue(known.l2.weight.requires_grad)
        self.assertFalse(known.B.requires_grad or known.psi_w2.requires_grad)
        self.assertTrue(learned.B.requires_grad and learned.psi_w2.requires_grad)
        torch.testing.assert_close(known.rate(x, x, w)[0], learned.rate(x, x, w)[0])
        torch.testing.assert_close(known.gradH(x), x)
        torch.testing.assert_close(fixed.rate(x, x, w)[0], x @ v.A.T + w @ v.PORTS)

    def test_oracle_matches_scalar_midpoint_all_coalitions_and_horizons(self):
        data = v.scenarios(77, 8)
        y, phi, errors = v.rollout(v.cores()[0], lambda x: x @ v.READOUT, data)
        np.testing.assert_allclose(y, data['target'], atol=1e-8, rtol=0)
        np.testing.assert_allclose(phi, data['reference'], atol=1e-8, rtol=0)
        self.assertLess(max(errors.values()), 1e-8)
        self.assertEqual(set(np.where(~data['active'])[1]), set(range(4)))
        self.assertFalse(data['ambiguous'].any())  # Empty primary control; see amendment 1.
        self.assertTrue(data['stress'].any())
        self.assertFalse((data['stress'] & ~data['active']).any())

    def test_abstention_keeps_width_and_conflict_separate(self):
        values = np.array([[-.1, .12, 0., .02], [.1, .20, .01, .03]])
        report = v.screen(values, np.ones(4, bool), np.ones(4))
        self.assertEqual((report['conflicts'], report['width_only']), (1, 1))
        self.assertEqual(report['coverage'], .5)
        self.assertEqual(report['error'], .5)
        self.assertEqual(report['random_error'], .5)
        held = v.screen(values[:, :1], np.ones(1, bool), None)
        self.assertNotIn('error', held)
        self.assertIsNone(v.screen(values[:, :1], np.ones(1, bool), np.ones(1))['error'])
