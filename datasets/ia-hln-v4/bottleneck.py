"""Sharp intervals for signed normalized net cycles with row and total releases."""

from itertools import combinations

import numpy as np

# Nonempty subsets of EU-UE, UI-IU, IE-EI, with singleton subsets first.
_SUBSETS = np.array([[bool(mask & 1 << bit) for bit in range(3)]
                     for mask in (1, 2, 4, 3, 5, 6, 7)])
_SIZE = _SUBSETS.sum(axis=1)
_SLOPE = np.array([1, 0, -1]) / _SIZE[:, None]
_DISTINCT_SLOPES = np.unique(_SLOPE)
_SLOPE_GROUPS = tuple(_SLOPE == slope for slope in _DISTINCT_SLOPES)
_WEIGHTS = np.zeros((7, 3, 3))
_FORWARD, _NEXT = [0, 1, 2], [1, 2, 0]
_WEIGHTS[:, _FORWARD, _NEXT] = _SUBSETS
_WEIGHTS[:, _NEXT, _FORWARD] = -_WEIGHTS[:, _FORWARD, _NEXT]


def current(full: np.ndarray) -> np.ndarray:
    """Signed E→U→I→E circulation as a percentage of each complete table's mass."""
    full = np.asarray(full, dtype=float)
    net = full[:, _FORWARD, _NEXT] - full[:, _NEXT, _FORWARD]
    signed = np.maximum(0, net.min(axis=1)) + np.minimum(0, net.max(axis=1))
    mass = full.sum(axis=(1, 2))
    return np.divide(signed, mass, out=np.zeros_like(signed), where=mass > 0) * 100


def _within_roundoff(left, right):
    # Match the v3 release's scale-relative allowance for short sums.
    scale = np.maximum(np.abs(left), np.abs(right))
    return left - right <= (8 * np.finfo(float).eps) * scale


def _max_envelope(intercepts, slopes, base_mass, lower, upper):
    """Maximize the lower envelope of (intercept+slope*x)/(base_mass+x)."""
    def envelope(x):
        return (intercepts + x[:, None] * slopes).min(axis=1) / (base_mass + x)

    best = np.maximum(envelope(lower), envelope(upper))
    for i, j in combinations(range(len(slopes)), 2):
        cross = (intercepts[:, i] - intercepts[:, j]) / (slopes[j] - slopes[i])
        best = np.maximum(best, envelope(np.clip(cross, lower, upper)))
    return best


def _signed_upper(weights, hidden, fixed, mandatory, capacity, mass, lower, upper):
    # For each subset, every missing unit in a row gets that row's best coefficient.
    masked = np.where(hidden[:, None], weights, -np.inf)
    coefficients = np.where(hidden.any(axis=2)[:, None], masked.max(axis=3), 0)
    baseline = ((fixed[:, None] * weights).sum(axis=(2, 3))
                + (coefficients * mandatory[:, None]).sum(axis=2))
    positive = np.where(coefficients > 0, capacity[:, None], 0).sum(axis=2)
    neutral = np.where(coefficients == 0, capacity[:, None], 0).sum(axis=2)
    # The three linear branches have slopes +1, 0, -1 before subset averaging.
    intercepts = np.stack((baseline, baseline + positive,
                           baseline + 2 * positive + neutral), axis=-1) / _SIZE[:, None]

    # In a lower envelope, branches with the same slope retain only the lowest intercept.
    compact = np.stack([intercepts[:, group].min(axis=1) for group in _SLOPE_GROUPS], axis=1)
    bottleneck = _max_envelope(compact, _DISTINCT_SLOPES, mass, lower, upper)
    single = np.maximum.reduce([
        _max_envelope(intercepts[:, idx], _SLOPE[idx], mass, lower, upper)
        for idx in range(3)
    ])
    return np.maximum(0, bottleneck) + np.minimum(0, single)


def interval(visible: np.ndarray, lower: np.ndarray, upper: np.ndarray,
             totals: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (sharp lower, sharp upper, feasible) vectors, each shaped [n].

    Visible EUI tables [n,3,3] are nonnegative real masses, with NaN only for
    hidden cells. Lower/upper [n,3] are finite absolute row bounds, and totals
    [n,2] contains the finite absolute total bounds with a positive lower bound.
    Bounds are in percentage points. Incompatible releases yield (0, 0, False).
    Missing cells are nonnegative; no column margins are imposed.
    """
    visible, lower, upper, totals = (np.asarray(x, dtype=float)
                                     for x in (visible, lower, upper, totals))
    hidden = np.isnan(visible)
    fixed = np.where(hidden, 0, visible)
    fixed_rows = fixed.sum(axis=2)
    open_rows = hidden.any(axis=2)
    row_min = np.where(open_rows, np.maximum(fixed_rows, lower), fixed_rows)
    row_max = np.where(open_rows, upper, fixed_rows)
    mass, max_mass = row_min.sum(axis=1), row_max.sum(axis=1)
    total_lower, total_upper = totals.T
    feasible = (
        (lower <= upper).all(axis=1)
        & _within_roundoff(row_min, upper).all(axis=1)
        & _within_roundoff(lower, row_max).all(axis=1)
        & (total_lower > 0)
        & (total_lower <= total_upper)
        & _within_roundoff(mass, total_upper)
        & _within_roundoff(total_lower, max_mass)
    )

    lo, hi = np.zeros_like(mass), np.zeros_like(mass)
    if not feasible.any():
        return lo, hi, feasible
    mandatory = (row_min - fixed_rows)[feasible]
    capacity = np.maximum(0, (row_max - row_min)[feasible])
    available = capacity.sum(axis=1)
    base = mass[feasible]
    need = np.clip(total_lower[feasible] - base, 0, available)
    allow = np.clip(total_upper[feasible] - base, 0, available)
    args = hidden[feasible], fixed[feasible], mandatory, capacity, base, need, allow
    hi[feasible] = 100 * _signed_upper(_WEIGHTS, *args)
    lo[feasible] = -100 * _signed_upper(-_WEIGHTS, *args)
    return lo, hi, feasible
