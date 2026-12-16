"""Sharp support intervals for partially observed 3x3 transition tables."""

import torch
from torch import Tensor


def _within_roundoff(left: Tensor, right: Tensor) -> Tensor:
    """Compare quantities assembled by up to two three-term reductions."""
    scale = torch.maximum(left.abs(), right.abs())
    return (left - right) <= (8 * torch.finfo(left.dtype).eps) * scale


def _max_optional(
    coefficient: Tensor, capacity: Tensor, required: Tensor, allowed: Tensor
) -> Tensor:
    profitable = torch.where(coefficient > 0, capacity, 0).sum(dim=1)
    amount = torch.minimum(torch.maximum(profitable, required), allowed)
    values, order = coefficient.sort(dim=1, descending=True, stable=True)
    slots = capacity.gather(1, order)
    preceding = torch.cat((torch.zeros_like(slots[:, :1]), slots[:, :-1].cumsum(1)), dim=1)
    fill = torch.minimum((amount[:, None] - preceding).clamp_min(0), slots)
    return (values * fill).sum(dim=1)


def support(
    w: Tensor, visible: Tensor, lower: Tensor, upper: Tensor, totals: Tensor
) -> tuple[Tensor, Tensor, Tensor]:
    """Return sharp minimum, maximum and feasibility vectors, each shaped [N].

    Inputs are CPU float64: weights and visible EUI cells [N, 3, 3],
    absolute row-total bounds [N, 3] each, and absolute table-total bounds
    [N, 2] in lower/upper order. Only visible cells may be NaN (hidden).
    Missing cells are nonnegative; no column constraints are imposed.
    Weights and bounds are finite. Infeasible samples return zero bounds
    with zero weight gradients; always check the feasibility vector.
    """
    hidden = visible.isnan()
    fixed = torch.where(hidden, 0, visible)
    fixed_rows = fixed.sum(dim=2)
    open_rows = hidden.any(dim=2)

    row_min = torch.where(open_rows, torch.maximum(fixed_rows, lower), fixed_rows)
    row_max = torch.where(open_rows, upper, fixed_rows)
    total_min = row_min.sum(dim=1)
    total_max = row_max.sum(dim=1)
    total_lower, total_upper = totals.unbind(dim=1)

    feasible = (
        (lower <= upper).all(dim=1)
        & _within_roundoff(row_min, upper).all(dim=1)
        & _within_roundoff(lower, row_max).all(dim=1)
        & (total_lower <= total_upper)
        & _within_roundoff(total_min, total_upper)
        & _within_roundoff(total_lower, total_max)
    )

    mandatory = (row_min - fixed_rows).clamp_min(0)
    capacity = (row_max - row_min).clamp_min(0)
    available = capacity.sum(dim=1)
    required = torch.minimum((total_lower - total_min).clamp_min(0), available)
    allowed = torch.minimum((total_upper - total_min).clamp_min(0), available)
    observed = (w * fixed).sum(dim=(1, 2))

    def maximum(weights: Tensor) -> Tensor:
        best_hidden = weights.masked_fill(~hidden, -torch.inf).amax(dim=2)
        coefficient = torch.where(open_rows, best_hidden, 0)
        baseline = (coefficient * mandatory).sum(dim=1)
        return baseline + _max_optional(coefficient, capacity, required, allowed)

    lo = observed - maximum(-w)
    hi = observed + maximum(w)
    return torch.where(feasible, lo, 0), torch.where(feasible, hi, 0), feasible
