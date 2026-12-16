"""Exact two-cell design for a conditional linear readout on 3x3 flow tables."""
from itertools import combinations, permutations

import numpy as np
import torch

PAIRS = tuple(combinations(range(9), 2))
NAMES = tuple(a+b for a in 'EUI' for b in 'EUI')
EYE = np.eye(9)
INC = np.vstack([EYE.reshape(3, 3, 9).sum(axis) for axis in (1, 0)])


def _geometry():
    # Differences of two matchings span all signed simple 4- and 6-cycles.
    matching = [np.eye(3, dtype=int)[list(p)].ravel() for p in permutations(range(3))]
    cycles = np.array([x-y for x, y in combinations(matching, 2)])
    by_pair, inverses = [], {}
    for pair in PAIRS:
        allowed = cycles[~cycles[:, list(pair)].any(1)]
        if len(allowed) != 3:
            raise RuntimeError('Unexpected cycle count')
        by_pair.append(allowed)
        # Five independent margins, two measurements, two extra active zeros.
        bases = []
        for i, j in PAIRS:
            a = np.vstack((INC[:5], EYE[[*pair, i, j]]))
            if abs(np.linalg.det(a)) > .5:
                bases.append(np.rint(np.linalg.inv(a)[:, :7]))
        inverses[pair] = np.stack(bases)
    return np.array(by_pair), inverses


CYCLES, INVERSES = _geometry()
USES = np.einsum('vk,pak->pav', INC, abs(CYCLES)) > 0
FIRST, SECOND = np.array(list(permutations(range(3), 2))).T


def _check(m):
    if m.ndim != 2 or m.shape[1] != 6 or not np.isfinite(m).all() or m.min() < 0:
        raise ValueError('Expected batches of nonnegative row and column sums')
    if not np.allclose(m[:, :3].sum(1), m[:, 3:].sum(1), atol=1e-10, rtol=1e-12):
        raise ValueError('Inconsistent margins')


def capacity(m):
    """Precompute feasible greedy allocations to all ordered cycle pairs from margins."""
    _check(m)
    def bottleneck(uses):
        return np.where(uses, m[:, None, None, :], np.inf).min(-1)
    h = bottleneck(USES)
    shared = bottleneck(USES[:, FIRST] & USES[:, SECOND])
    first = h[:, :, FIRST]
    second = np.minimum(h[:, :, SECOND], shared-first)
    return tuple(torch.tensor(x, dtype=torch.float64) for x in (first, second))


def widths(w, cap):
    """Batch x 36 ex-ante worst indistinguishability diameters. No cells needed."""
    gains = (w @ w.new_tensor(CYCLES.reshape(-1, 9)).T).abs().reshape(-1, 36, 3)
    return (gains[:, :, FIRST]*cap[0] + gains[:, :, SECOND]*cap[1]).amax(-1)


def bounds(m, w, pair, values):
    """Post-measurement sharp bounds given only margins, weights and two entries."""
    _check(m)
    if w.shape != (len(m), 9) or values.shape != (len(m), 2):
        raise ValueError('One coefficient vector and two cells per table required')
    rhs = np.column_stack((m[:, :5], values))
    vertices = np.einsum('vij,nj->nvi', INVERSES[pair], rhs)
    feasible = (vertices >= -1e-10).all(-1)
    if not feasible.any(1).all() or not np.isfinite(w).all():
        raise ValueError('Incompatible or nonfinite inputs')
    scores = np.einsum('nvi,ni->nv', vertices, w)
    return np.column_stack((np.where(feasible, scores, np.inf).min(1),
                            np.where(feasible, scores, -np.inf).max(1)))
