"""Two queried cells: fit on complete historical tables; deploy from margins and two entries."""
import csv
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
import torch as t
from torch.nn.functional import pad

from cell_design import INC, PAIRS, bounds, capacity, widths

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'ia-hln-pilot'))
import pilot_ia as old

CFG = json.loads((ROOT / 'protocol.json').read_text())


def batch(f):
    f = np.asarray(f, float)
    f = f/f.sum(1, keepdims=True)
    m = f @ INC.T
    independent = (m[:, :3, None]*m[:, None, 3:]).reshape(-1, 9)
    return dict(m=m, f=f, centered=t.tensor(f-independent), cap=capacity(m))


def panels():
    with old.bounds.FLOW_PATH.open() as stream:
        tables = {(r['country'], int(r['period'][:4])*4 + int(r['period'][-1])-1): table
                  for r, table in old.bounds.eligible_quarter_counts(csv.DictReader(stream))}
    result = old.linked()
    for p in result:
        p.update(batch([tables[c, q-1] for c, q in p['keys']]))
        p['anchor'] = t.tensor(p['controls']['OLS'])
    return result


def gauge(w):
    """Remove row and column offsets; retain four interactions."""
    a = w.reshape(-1, 3, 3)
    return (a - a[:, -1:, :] - a[:, :, -1:] + a[:, -1:, -1:]).reshape(-1, 9)


def reweight(m):
    """Derivative of the unemployment rate towards persistence, not the level."""
    r, c = m[:, :3], m[:, 3:]
    p = c[:, :2].sum(1)
    gradient = np.column_stack((-c[:, 1], c[:, 0], np.zeros(len(p))))*100/p[:, None]**2
    return gauge(((c/r)[:, :, None]*gradient[:, None, :]).reshape(-1, 9))


def readout(net, p):
    """No flow access. IA-HLN impulse coefficients now price four interactions."""
    state, coefficients = net(p['x'], p['x'].new_zeros(len(p['x']), 3))
    w = pad(coefficients.reshape(-1, 2, 2), (0, 1, 0, 1)).reshape(-1, 9)*100
    if net.arm == 'no_flow':
        w = w*0
    return p['anchor'] + state[:, 2], w


def fit(tr, val, encoder, arm, seed, epochs=CFG['epochs']):
    t.manual_seed(seed)
    net = old.IAHLN(tr['x'].size(-1), encoder, arm)
    opt = t.optim.Adam(net.parameters(), lr=CFG['lr'])
    best = float('inf')
    for step in range(1, epochs+1):
        net.train()
        opt.zero_grad()
        b, w = readout(net, tr)
        adjustment = (w*tr['centered']).sum(1)
        loss = (b + adjustment - tr['y'][:, 2]).square()
        if arm not in ('no_flow', 'plain'):
            reg = (adjustment if arm == 'ridge' else
                   widths(w, tr['cap']).amin(1)/2)
            loss = loss + CFG['fit_diameter_weight']*reg.square()
        loss.mean().backward()
        opt.step()
        net.eval()
        with t.no_grad():
            b, w = readout(net, val)
            query = widths(w, val['cap']).argmin(1).numpy()
            ends = acquire(val['m'], w.numpy(), query, lambda rows, cols: val['f'][rows, cols])
            err = abs(b.numpy()+ends.mean(1)-val['y'][:, 2].numpy()).mean()
            if not np.isfinite(err):
                raise ValueError('Invalid validation loss')
            if err < best:
                state, selected, best = deepcopy(net.state_dict()), step, err
    net.load_state_dict(state)
    return net, selected


def policies(m, w):
    """Return ex ante queries without any access to the table interior."""
    diam = widths(t.tensor(w), capacity(m)).numpy()
    def restricted(test):
        indices = np.array([k for k, (a, b) in enumerate(PAIRS) if test(a, b)])
        return indices[diam[:, indices].argmin(1)]
    # Ranking cells by double-centered coefficient magnitude is gauge invariant.
    a = w.reshape(-1, 3, 3)
    importance = abs(a-a.mean(1, keepdims=True)-a.mean(2, keepdims=True)
                     +a.mean((1,2), keepdims=True)).reshape(-1,9)
    return {
        'optimal':diam.argmin(1),
        'row':restricted(lambda a,b:a//3 == b//3),
        'column':restricted(lambda a,b:a%3 == b%3),
        'row_or_column':restricted(lambda a,b:a//3 == b//3 or a%3 == b%3),
        'to_U':np.full(len(m), PAIRS.index((1,4))),
        'importance':importance[:, PAIRS].sum(-1).argmax(1)
    }, diam


def acquire(m, w, choices, reveal):
    """The measurement interface receives just two indices per selected row."""
    queried = np.asarray(PAIRS)[choices]
    values = reveal(np.arange(len(m))[:, None], queried)
    if values.shape != (len(m), 2):
        raise ValueError('Expected exactly two answers per table')
    output = np.empty_like(values, dtype=float)
    for k in np.unique(choices):
        ix = choices == k
        output[ix] = bounds(m[ix], w[ix], PAIRS[k], values[ix])
    offset = np.einsum('nij,ni,nj->n', w.reshape(-1,3,3), m[:, :3], m[:, 3:])
    return output-offset[:, None]


def ranges(p, w):
    """Audit only: score all counterfactual policies AFTER choosing the query."""
    f, m = p['f'], p['m']
    ends = [acquire(m, w, np.full(len(f), k), lambda i, j: f[i, j]) for k in range(36)]
    return np.stack(ends, 1).transpose(2, 0, 1)
