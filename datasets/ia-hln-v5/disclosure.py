"""One-cell information policy. Only replay() has access to held-back values."""
from dataclasses import dataclass

import numpy as np

from states import Certificate, bounds, decided, signed


def support(shown, box, rows, origin):
    """Marginal feasible cell interval for candidate (batch row, origin state)."""
    lower, upper, totals = box
    fixed = np.nansum(shown, axis=2)
    missing = np.isnan(shown).sum(axis=2)
    low = np.where(missing, np.maximum(fixed, lower), fixed)
    high = np.where(missing, upper, fixed)
    idx = rows, origin
    rest_low = low.sum(1)[rows] - low[idx]
    rest_high = high.sum(1)[rows] - high[idx]
    minimum = np.maximum(low[idx], totals[rows, 0] - rest_high)
    maximum = np.minimum(high[idx], totals[rows, 1] - rest_low)
    a = np.where(missing[idx] > 1, 0., np.maximum(0., minimum - fixed[idx]))
    b = np.maximum(0., maximum - fixed[idx])
    if (a > b + 1e-9).any():
        raise ValueError("Empty marginal support on a feasible table")
    return a, np.maximum(a, b)


def _candidates(shown, label):
    return np.nonzero(np.isnan(shown.reshape(-1, 9)) & (label == '?')[:, None])


def _update(shown, box, rows, cells, values):
    revealed = shown[rows].copy().reshape(-1, 9)
    revealed[np.arange(len(rows)), cells] = values
    return bounds(revealed.reshape(-1, 3, 3), tuple(x[rows] for x in box))


def choose(shown, box, points=17):
    """Cell index 0..8 in E/U/I row-major order, or -1 for no query."""
    if not isinstance(points, int) or points < 1:
        raise ValueError("Expected a positive integer grid size")
    labels = bounds(shown, box).label
    rows, cells = _candidates(shown, labels)
    choice = np.full(len(shown), -1)
    if not len(rows):
        return choice
    left, right = support(shown, box, rows, cells // 3)
    scores = np.zeros((len(shown), 9), dtype=int)
    for j in range(points):
        value = left + (right - left) * ((j + 0.5) / points)
        cert = _update(shown, box, rows, cells, value)
        if not cert.valid.all():
            raise ArithmeticError("A hypothetical cell was outside its projected support")
        # One extra resolution dominates all possible directional tie-breaks.
        lab = cert.label
        scores[rows, cells] += (points + 1) * decided(lab) + signed(lab)
    scores[rows, cells] += 1  # observed cells cannot tie even an uninformative query
    active = np.unique(rows)
    choice[active] = scores[active].argmax(1)
    return choice


@dataclass(frozen=True)
class Replay:
    before: Certificate
    after: Certificate
    choice: np.ndarray
    uniform: np.ndarray
    oracle: np.ndarray
    uniform_signed: np.ndarray
    oracle_signed: np.ndarray
    first: np.ndarray
    first_signed: np.ndarray
    off_diagonal: np.ndarray
    off_diagonal_signed: np.ndarray


def replay(shown, box, actual, points=17):
    """Score the locked choice. The hindsight columns are separate metric ceilings."""
    choice = choose(shown, box, points)
    if not np.isfinite(actual).all() or not np.array_equal(
            shown[np.isfinite(shown)], actual[np.isfinite(shown)]):
        raise ValueError("Replay needs a complete table preserving every known cell")
    before = bounds(shown, box)
    rows, cells = _candidates(shown, before.label)
    chosen = cells == choice[rows]
    queried = choice >= 0
    if not np.array_equal(rows[chosen], np.flatnonzero(queried)):
        raise AssertionError("Missing or duplicate query")
    lo, hi, valid = before.lo.copy(), before.hi.copy(), before.valid.copy()
    initial = (decided(before.label), signed(before.label))
    uniform = [a.astype(float) for a in initial]
    oracle = [a.astype(float) for a in initial]
    first = [a.astype(float) for a in initial]
    off_diagonal = [a.astype(float) for a in initial]
    if len(rows):
        values = actual.reshape(-1, 9)[rows, cells]
        refined = _update(shown, box, rows, cells, values)
        lo[queried], hi[queried], valid[queried] = (
            x[chosen] for x in (refined.lo, refined.hi, refined.valid))
        counts = np.bincount(rows, minlength=len(shown))
        off = (cells // 3) != (cells % 3)
        n_off = np.bincount(rows[off], minlength=len(shown))
        eligible = off | (n_off[rows] == 0)
        first_idx = np.unique(rows, return_index=True)[1]
        for i, metric in enumerate((decided, signed)):
            hit = metric(refined.label)
            successes = np.bincount(rows, weights=hit, minlength=len(shown))
            uniform[i][queried] = successes[queried] / counts[queried]
            oracle[i][queried] = successes[queried] > 0
            first[i][queried] = hit[first_idx]
            subset = np.bincount(rows, weights=hit & eligible, minlength=len(shown))
            allowed = np.bincount(rows[eligible], minlength=len(shown))
            off_diagonal[i][queried] = subset[queried] / allowed[queried]
    return Replay(before, Certificate(lo, hi, valid), choice,
                  uniform[0], oracle[0], uniform[1], oracle[1], *first, *off_diagonal)
