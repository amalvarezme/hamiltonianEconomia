import unittest

import torch

from dynamics import stationary, transition


def solve_stationary(matrix):
    """Independent linear-system oracle for a small row-stochastic matrix."""
    identity = torch.eye(3, dtype=matrix.dtype)
    equations = (matrix - identity).transpose(-1, -2).clone()
    equations[..., -1, :] = 1.0
    target = matrix.new_tensor([0.0, 0.0, 1.0]).expand(matrix.shape[:-1])
    return torch.linalg.solve(equations, target)


class DynamicsTest(unittest.TestCase):
    def setUp(self):
        self.proposal = torch.tensor(
            [
                [[0.75, 0.20, 0.05], [0.10, 0.70, 0.20], [0.20, 0.05, 0.75]],
                [[0.90, 0.06, 0.04], [0.30, 0.60, 0.10], [0.09, 0.03, 0.88]],
            ],
            dtype=torch.float64,
        )
        self.reference = torch.tensor(
            [
                [[0.87, 0.10, 0.03], [0.65, 0.30, 0.05], [0.10, 0.02, 0.88]],
                [[0.74, 0.21, 0.05], [0.16, 0.75, 0.09], [0.07, 0.02, 0.91]],
            ],
            dtype=torch.float64,
        )

    def assertClose(self, actual, expected):
        torch.testing.assert_close(actual, expected, atol=1e-12, rtol=1e-12)

    def test_stationary_matches_linear_system(self):
        for matrix in (self.proposal, self.reference):
            self.assertClose(stationary(matrix), solve_stationary(matrix))

    def test_markov_interpolates_stationary_flow_analytically(self):
        pi = solve_stationary(self.proposal)
        flow = pi.unsqueeze(-1) * self.proposal
        symmetric = (flow + flow.transpose(-1, -2)) / 2
        for alpha in (0.0, 0.5, 1.0):
            with self.subTest(alpha=alpha):
                actual = transition(self.proposal, self.reference, "markov", alpha)
                self.assertClose(pi.unsqueeze(-1) * actual, (1 - alpha) * symmetric + alpha * flow)

    def test_continuous_maps_match_analytic_generators(self):
        diag = self.proposal.diagonal(dim1=-2, dim2=-1)
        rate = -diag.log()
        stay = torch.diag_embed(diag)
        generator = rate.unsqueeze(-1) * (self.proposal - stay) / (1 - diag).unsqueeze(-1)
        generator -= torch.diag_embed(rate)
        # Q + I is stochastic on this fixture; use the same independent oracle.
        pi = solve_stationary(generator + torch.eye(3, dtype=generator.dtype))
        pi_ref = solve_stationary(self.reference)
        when = {"ctmc": pi, "ph": pi_ref}
        flux = pi.unsqueeze(-1) * generator
        reversed_flux = flux.transpose(-1, -2)
        for kind, divisor in when.items():
            for alpha in (0.0, 0.5, 1.0):
                with self.subTest(kind=kind, alpha=alpha):
                    scaled_flux = ((1 + alpha) * flux + (1 - alpha) * reversed_flux) / 2
                    expected = torch.matrix_exp(scaled_flux / divisor.unsqueeze(-1))
                    self.assertClose(transition(self.proposal, self.reference, kind, alpha), expected)

    def test_all_outputs_conserve_mass_and_alpha_zero_balances_flows(self):
        for kind in ("markov", "ctmc", "ph"):
            for alpha in (0.0, 0.5, 1.0):
                with self.subTest(kind=kind, alpha=alpha):
                    actual = transition(self.proposal, self.reference, kind, alpha)
                    pi = solve_stationary(actual)
                    self.assertEqual(actual.shape, self.proposal.shape)
                    self.assertEqual(actual.dtype, self.proposal.dtype)
                    self.assertTrue(bool((actual > 0).all()))
                    self.assertClose(actual.sum(dim=-1), torch.ones_like(pi))
                    flow = pi.unsqueeze(-1) * actual
                    asymmetry = flow - flow.transpose(-1, -2)
                    if alpha == 0:
                        self.assertClose(asymmetry, torch.zeros_like(asymmetry))
                    else:
                        self.assertGreater(float(asymmetry.abs().max()), 1e-5)
                    if kind != "ctmc":
                        self.assertClose(pi, solve_stationary(self.reference if kind == "ph" else self.proposal))

    def test_reference_only_changes_the_anchored_map(self):
        for alpha in (0.0, 0.5, 1.0):
            with self.subTest(alpha=alpha):
                ctmc = transition(self.proposal, self.reference, "ctmc", alpha)
                self.assertClose(transition(self.proposal, self.proposal, "ctmc", alpha), ctmc)
                ph = transition(self.proposal, self.reference, "ph", alpha)
                self.assertGreater(float((ctmc - ph).abs().max()), 1e-3)

    def test_continuous_maps_are_differentiable_in_logits(self):
        previous_threads = torch.get_num_threads()
        torch.set_num_threads(1)
        try:
            logits = self.proposal[:1].log().requires_grad_()
            for kind in ("ctmc", "ph"):
                with self.subTest(kind=kind):
                    self.assertTrue(
                        torch.autograd.gradcheck(
                            lambda x: transition(x.softmax(dim=-1), self.reference[:1], kind, 0.5),
                            (logits,),
                        )
                    )
        finally:
            torch.set_num_threads(previous_threads)

    def test_exit_rates_remain_positive_for_rounded_near_sticky_rows(self):
        proposal = torch.tensor(
            [[[1.0, 2e-18, 1e-18], [1e-18, 1.0, 2e-18], [2e-18, 1e-18, 1.0]]],
            dtype=torch.float64,
        )
        for kind in ("ctmc", "ph"):
            with self.subTest(kind=kind):
                actual = transition(proposal, proposal, kind, 1.0)
                self.assertTrue(bool((actual > 0).all()))
                torch.testing.assert_close(actual, proposal, atol=0, rtol=1e-12)


if __name__ == "__main__":
    unittest.main()
