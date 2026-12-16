"""Independent midpoint solve and exact-range tests."""

import unittest

import torch

from cayley import envelope, response


def tensor(values):
    return torch.tensor(values, dtype=torch.float64)


def direct_next(k, state, drive, decay, offset, gain):
    a = offset + gain * k
    operator = torch.stack((-decay[..., 0].expand_as(a), -a, a, -decay[..., 1].expand_as(a)), dim=-1)
    operator = operator.reshape(*a.shape, 2, 2)
    half = operator / 2
    identity = torch.eye(2, dtype=state.dtype)
    rhs = ((identity + half) @ state.unsqueeze(-1)) + drive.unsqueeze(-1)
    return torch.linalg.solve(identity - half, rhs).squeeze(-1)


def direct_delta(k, state, drive, read, decay, offset, gain):
    next_at_k = direct_next(k, state, drive, decay, offset, gain)
    baseline = direct_next(torch.zeros_like(k), state, drive, decay, offset, gain)
    return ((next_at_k - baseline) * read).sum(dim=-1)


class CayleyTests(unittest.TestCase):
    def test_response_matches_direct_solve_and_storage_balance(self):
        k = tensor([-1.3, 0.0, 1.8])
        state = tensor([[1.0, 2.0], [-2.0, 1.0], [0.3, -1.5]])
        drive = tensor([[0.0, 0.0], [0.3, -0.1], [0.8, 1.2]])
        decay = tensor([[0.0, 0.0], [0.4, 0.8], [1.2, 0.1]])
        offset = tensor([0.3, -0.2, -1.4])
        gain = tensor([3.0, 1.1, -2.3])
        baseline = direct_next(torch.zeros_like(k), state, drive, decay, offset, gain)
        columns = []
        for read in torch.eye(2, dtype=k.dtype):
            read = read.expand_as(state)
            observed = response(k, state, drive, read, decay, offset, gain)
            expected = direct_delta(k, state, drive, read, decay, offset, gain)
            torch.testing.assert_close(observed, expected, rtol=1e-13, atol=1e-13)
            self.assertEqual(observed[1].item(), 0.0)
            columns.append(observed)
        step = baseline + torch.stack(columns, dim=-1)
        midpoint = (state + step) / 2
        change = (step.square() - state.square()).sum(dim=-1) / 2
        balance = (midpoint * drive - decay * midpoint.square()).sum(dim=-1)
        torch.testing.assert_close(change, balance, rtol=1e-13, atol=1e-13)
        self.assertAlmostEqual(change[0].item(), 0.0, places=13)

    def test_both_interior_extrema_are_missed_at_endpoints(self):
        args = (tensor([[1, 0]]), tensor([[0, 0]]), tensor([[0, 1]]),
                tensor([[0, 0]]), tensor([0]), tensor([2]))
        lo, hi = tensor([-3]), tensor([3])
        low, high = envelope(lo, hi, *args)
        torch.testing.assert_close(low, tensor([-1]))
        torch.testing.assert_close(high, tensor([1]))
        self.assertGreater(response(lo, *args).item(), low.item())
        self.assertLess(response(hi, *args).item(), high.item())
        low, high = envelope(tensor([2]), tensor([3]), *args)
        torch.testing.assert_close(low, tensor([0.6]))
        torch.testing.assert_close(high, tensor([0.8]))

    def test_envelope_matches_dense_independent_solve_grid(self):
        g = torch.Generator().manual_seed(108)
        n, size = 24, 8193
        state, drive, read, decay = torch.rand(4, n, 2, generator=g, dtype=torch.float64)
        state, drive, read = 2 * state - 1, 2 * drive - 1, 2 * read - 1
        offset, gain = 6 * torch.rand(2, n, generator=g, dtype=torch.float64) - 3
        lo = torch.linspace(-3, 1, n, dtype=torch.float64)
        hi = lo + torch.linspace(0, 5, n, dtype=torch.float64)
        args = (state, drive, read, decay, offset, gain)
        grid = lo + (hi - lo) * torch.linspace(0, 1, size, dtype=lo.dtype)[:, None]
        samples = direct_delta(grid, *args)
        low, high = envelope(lo, hi, *args)
        self.assertTrue(torch.all(low <= samples.min(dim=0).values + 1e-12))
        self.assertTrue(torch.all(high >= samples.max(dim=0).values - 1e-12))
        torch.testing.assert_close(low, samples.min(dim=0).values, rtol=0, atol=3e-7)
        torch.testing.assert_close(high, samples.max(dim=0).values, rtol=0, atol=3e-7)

    def test_degenerate_rows_and_boundary_gradients(self):
        lo, hi = tensor([-3, -2, -1, 3, 0, 1]), tensor([3, 2, 3, 3, 3, 3])
        state = tensor([[1, 0]] * 6)
        drive = tensor([[0, 0]] * 6)
        read = tensor([[1, 0], [0, 1], [0, 0], [0, 1], [1, 0], [0, 1]])
        decay = tensor([[0, 0]] * 6)
        offset, gain = tensor([0, 1, -1, 0, 0, 0]), tensor([2, 0, -2, 2, 2, 2])
        inputs = (lo, hi, state, drive, read, decay, offset, gain)
        for value in inputs:
            value.requires_grad_()
        low, high = envelope(*inputs)
        torch.testing.assert_close(low, tensor([-1.8, 0, 0, 0.6, -1.8, 0.6]))
        torch.testing.assert_close(high, tensor([0, 0, 0, 0.6, 0, 1]))
        (low + high).sum().backward()
        self.assertTrue(all(torch.isfinite(value.grad).all() for value in inputs))
        self.assertAlmostEqual(hi.grad[-1].item(), -0.16, places=13)

    def test_small_shift_is_not_lost_against_nonzero_offset(self):
        observed = response(tensor([1e-18]), tensor([[1, 0]]), tensor([[0, 0]]),
                            tensor([[0, 1]]), tensor([[0, 0]]), tensor([1]), tensor([2]))
        torch.testing.assert_close(observed, tensor([9.6e-19]), rtol=1e-13, atol=0)

    def test_response_and_envelope_gradients_match_finite_differences(self):
        args = (tensor([[1.2, -0.2]]), tensor([[0.1, 0.3]]), tensor([[0.2, 0.9]]),
                tensor([[0.3, 0.4]]), tensor([0.35]), tensor([2.2]))
        for value in args:
            value.requires_grad_()
        self.assertTrue(torch.autograd.gradcheck(response, (tensor([0.3]).requires_grad_(), *args)))
        bounds = (tensor([-4]).requires_grad_(), tensor([4]).requires_grad_())
        self.assertTrue(torch.autograd.gradcheck(envelope, (*bounds, *args)))
        bounds = (tensor([2]).requires_grad_(), tensor([4]).requires_grad_())
        self.assertTrue(torch.autograd.gradcheck(envelope, (*bounds, *args)))
