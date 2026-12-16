"""Differentiable E/U/I transition maps for the standalone Transformer pilot."""

import torch
from torch import Tensor


def _stationary_from_edges(edges: Tensor) -> Tensor:
    """Normalize the weights of the directed spanning trees into each root."""
    eu, ei = edges[..., 0, 1], edges[..., 0, 2]
    ue, ui = edges[..., 1, 0], edges[..., 1, 2]
    ie, iu = edges[..., 2, 0], edges[..., 2, 1]
    weights = torch.stack(
        (
            ue * ie + ue * iu + ui * ie,
            eu * iu + eu * ie + ei * iu,
            ei * ui + ei * ue + eu * ui,
        ),
        dim=-1,
    )
    return weights / weights.sum(dim=-1, keepdim=True)


def stationary(matrix: Tensor) -> Tensor:
    """Return the invariant row distribution of each positive stochastic matrix."""
    return _stationary_from_edges(matrix)


def _row_generator(proposal: Tensor) -> Tensor:
    diagonal = proposal.diagonal(dim1=-2, dim2=-1)
    off_diagonal = proposal - torch.diag_embed(diagonal)
    exit_mass = off_diagonal.sum(dim=-1)
    # exit_mass == 1 - diagonal mathematically, but preserves near-sticky rows
    # when their diagonal rounds to 1. Avoid log1p(-1) on the inactive branch.
    near_sticky = diagonal > 0.5
    small_exit_mass = torch.where(near_sticky, exit_mass, 0.0)
    exit_rate = torch.where(near_sticky, -torch.log1p(-small_exit_mass), -diagonal.log())
    rates = off_diagonal * (exit_rate / exit_mass).unsqueeze(-1)
    return rates - torch.diag_embed(rates.sum(dim=-1))


def transition(proposal: Tensor, reference: Tensor, kind: str, alpha: float) -> Tensor:
    """Map batched positive row-stochastic (n, 3, 3) float64 CPU tensors.

    Alpha in [0, 1] scales the stationary circulation component of the
    discrete flow (markov) or generator flow (ctmc and ph). Only ph uses the
    history-only reference, to anchor the invariant distribution.
    """
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be in [0, 1]")
    if kind == "markov":
        pi = stationary(proposal).unsqueeze(-1)
        flow = pi * proposal
        reversible = (flow + flow.transpose(-1, -2)) / (2.0 * pi)
        return (1.0 - alpha) * reversible + alpha * proposal
    if kind not in ("ctmc", "ph"):
        raise ValueError(f"Unknown transition kind: {kind}")

    generator = _row_generator(proposal)
    pi = _stationary_from_edges(generator).unsqueeze(-1)
    flow = pi * generator
    # S + alpha*A as a convex combination of L and its stationary reverse.
    combined = ((1.0 + alpha) * flow + (1.0 - alpha) * flow.transpose(-1, -2)) / 2.0
    divisor = stationary(reference).unsqueeze(-1) if kind == "ph" else pi
    return torch.matrix_exp(combined / divisor)
