"""Contract tests using direct enumeration, independent of the support solver."""

from itertools import product
from random import Random
import unittest

import torch

from intervals import support


NAN = float("nan")


def tensor(data):
    return torch.tensor(data, dtype=torch.float64)


def integer_oracle(weights, visible, lower, upper, totals):
    row_choices = []
    for w_row, cells, lo, hi in zip(weights, visible, lower, upper):
        choices = [(x,) if x == x else range(hi + 1) for x in cells]
        row_choices.append([
            (sum(row), sum(w * x for w, x in zip(w_row, row)))
            for row in product(*choices)
            if lo <= sum(row) <= hi
        ])
    objectives = [
        sum(value for _, value in table)
        for table in product(*row_choices)
        if totals[0] <= sum(mass for mass, _ in table) <= totals[1]
    ]
    return (min(objectives), max(objectives), True) if objectives else (0, 0, False)


class SupportTests(unittest.TestCase):
    def test_matches_integer_oracle_in_mixed_batch(self):
        rng = Random(1907)
        known, unknown = [[1, 0, 1], [0, 3, 0], [1, 0, 0]], [[NAN] * 3 for _ in range(3)]
        weights = [[-1, 3, -4], [2, -1, 0], [5, -2, 1]]
        cases = [
            (weights, known, [2, 3, 1], [2, 3, 1], [6, 6]),
            (weights, known, [2, 4, 1], [2, 5, 1], [6, 8]),
            (weights, unknown, [0, 0, 0], [3, 3, 3], [0, 6]),
            (weights, unknown, [1, 1, 1], [3, 3, 3], [0, 2]),
            (weights, unknown, [0, 0, 0], [3, 3, 3], [10, 11]),
            (weights, unknown, [0, 3, 0], [1, 2, 3], [0, 6]),
            (weights, unknown, [0, 0, 0], [1, 2, 3], [4, 3]),
        ]
        for _ in range(70):
            cells = [[rng.choice([0, 1, 2, NAN, NAN]) for _ in range(3)] for _ in range(3)]
            costs = [[rng.randint(-4, 4) for _ in range(3)] for _ in range(3)]
            lower = [rng.randint(0, 2) for _ in range(3)]
            upper = [rng.randint(l, 4) for l in lower]
            totals = sorted(rng.choices(range(12), k=2))
            cases.append((costs, cells, lower, upper, totals))
        expected_lo, expected_hi, expected_feasible = zip(*(integer_oracle(*c) for c in cases))
        lo, hi, feasible = support(*(tensor(column) for column in zip(*cases)))
        self.assertEqual(lo.tolist(), list(expected_lo))
        self.assertEqual(hi.tolist(), list(expected_hi))
        self.assertEqual(feasible.dtype, torch.bool)
        self.assertEqual(feasible.tolist(), list(expected_feasible))

    def test_subgradients_are_completion_witnesses_and_zero_on_infeasible(self):
        weights = [[1, 2, 9], [4, 5, 6], [-9, 8, 3]]
        observed = [[NAN, 1, NAN], [2, 0, 0], [0, 0, 1]]
        w = tensor([weights, weights]).requires_grad_()
        args = (tensor([observed, observed]), tensor([[1, 2, 1]] * 2),
                tensor([[5, 7, 1]] * 2), tensor([[7, 7], [9, 9]]))
        lo, hi, feasible = support(w, *args)
        self.assertEqual(feasible.tolist(), [True, False])
        self.assertEqual(lo.tolist(), [16, 0])
        self.assertEqual(hi.tolist(), [40, 0])
        lo_grad, = torch.autograd.grad(lo.sum(), w, retain_graph=True)
        hi_grad, = torch.autograd.grad(hi.sum(), w)
        torch.testing.assert_close(lo_grad[0], tensor([[3, 1, 0], [2, 0, 0], [0, 0, 1]]))
        torch.testing.assert_close(hi_grad[0], tensor([[0, 1, 3], [2, 0, 0], [0, 0, 1]]))
        for grad in (lo_grad, hi_grad):
            torch.testing.assert_close(grad[1], torch.zeros_like(grad[1]))

    def test_removing_observations_or_widening_intervals_does_not_narrow_bounds(self):
        weights = tensor([[[1, -2, 5], [4, 2, -1], [1, 8, 3]]] * 4)
        complete = [[1, 0, 1], [0, 2, 0], [1, 0, 0]]
        partial = [[NAN, 0, NAN], [NAN, 2, 0], [NAN, 0, NAN]]
        unknown = [[NAN] * 3 for _ in range(3)]
        lo, hi, feasible = support(
            weights, tensor([complete, partial, partial, unknown]),
            tensor([[2, 2, 1], [2, 2, 1], [1, 2, 0], [0, 0, 0]]),
            tensor([[2, 2, 1], [2, 2, 1], [3, 3, 3], [4, 4, 4]]),
            tensor([[5, 5], [5, 5], [4, 6], [0, 9]]),
        )
        self.assertTrue(feasible.all())
        self.assertEqual((lo[0].item(), hi[0].item()), (11, 11))
        self.assertTrue((lo[1:] < lo[:-1]).all())
        self.assertTrue((hi[1:] > hi[:-1]).all())

    def test_numerical_noise_does_not_hide_incompatible_small_intervals(self):
        w = tensor([[[1, 1, 1]] * 3] * 3)
        cells = tensor([[[0.1, 0.2, 0], [0, 0, 0], [0, 0, 0]]] * 3)
        bounds = tensor([[0.3, 0, 0]] * 3)
        lo, hi, feasible = support(
            w, cells, bounds, bounds, tensor([[0.3, 0.3], [0, 0.3 - 1e-12], [0, 1e-20]])
        )
        self.assertEqual(feasible.tolist(), [True, False, False])
        torch.testing.assert_close(lo, tensor([0.3, 0, 0]))
        torch.testing.assert_close(lo, hi)
