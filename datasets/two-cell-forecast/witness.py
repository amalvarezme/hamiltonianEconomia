"""Independent difference-polytope construction: no enumeration of simple cycles."""
from itertools import product
import json

import numpy as np

from cell_design import INC, NAMES, PAIRS, bounds, capacity, widths


def extrema(m, w, pair):
    """Two tables attaining the worst case, NOT the actual observed table."""
    # In a zero-sum triple its positive mass equals the largest absolute entry.
    caps = np.minimum(m[:, :3, None], m[:, None, 3:]).reshape(-1, 9)
    eye = np.eye(9)
    candidates = []
    for a, b in PAIRS:
        matrix = np.vstack([INC[:5], eye[[*pair, a, b]]])
        if np.linalg.matrix_rank(matrix) != 9:
            continue
        basis = np.linalg.inv(matrix)[:, -2:]
        for s, u in product((-1, 1), repeat=2):
            candidates.append((caps[:, [a, b]]*[s, u]) @ basis.T)
    x = np.stack(candidates, 1)
    feasible = (abs(x) <= caps[:, None, :]+1e-12).all(-1)
    scores = (x*w[:, None, :]).sum(-1)
    if not feasible.any(1).all():
        raise ValueError('Empty difference polytope')
    diff = x[np.arange(len(m)), np.where(feasible, scores, -np.inf).argmax(1)]
    pos, neg = np.maximum(diff, 0), np.maximum(-diff, 0)
    left = np.maximum(m-pos@INC.T, 0)
    total = left[:, :3].sum(1)
    common = left[:, :3, None]*left[:, None, 3:]/np.where(total>0, total, 1)[:, None, None]
    return neg+common.reshape(-1, 9), pos+common.reshape(-1, 9)


def audit():
    import torch as t
    from forecast import panels, fit, readout
    t.set_num_threads(1)
    t.set_default_dtype(t.float64)
    t.use_deterministic_algorithms(True)
    tr, val, test = panels()
    model, epoch = fit(tr, val, 'attention', 'certified', 801)
    with t.no_grad():
        _, weights = readout(model, test)
    m, w = test['m'], weights.numpy()
    d = widths(weights, capacity(m)).numpy()
    witness = None
    for k, pair in enumerate(PAIRS):
        low, high = extrema(m, w, pair)
        np.testing.assert_allclose(((high-low)*w).sum(1), d[:, k], atol=1e-10, rtol=0)
        if k == d[0].argmin():
            post = bounds(m, w, pair, low[:, pair])
            np.testing.assert_allclose(post[:, 1]-post[:, 0], d[:, k], atol=1e-10)
            witness = dict(context=test['keys'][0], epoch=epoch,
                           cells=[NAMES[j] for j in pair], weights=w[0].tolist(),
                           masses=m[0].tolist(), low=low[0].tolist(), high=high[0].tolist(),
                           score_gap_pp=d[0,k], comparisons=d.size)
    return witness


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
