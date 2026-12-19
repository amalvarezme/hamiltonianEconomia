"""v4b.3: evaluate the immutable v4b.2 detector on new systems and equivalence sets."""
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

import evaluate_v4b2 as src
from test_v4a import order_average


HERE = Path(__file__).resolve().parent
LEVELS = (.2, .6, 1.2, 1.8)
FAMILIES = ('source', 'directional', 'localized')
METHODS = ('structural', 'spread', 'magnitude', 'ideal_input')
SOURCE_DIGEST = 'f26d0138849739362989f4bc340c1eb4171283aa8664ca75d23a4584f0b1db8a'


class System(src.Dynamics):
    def __init__(self, seed):
        super().__init__()
        rng = np.random.default_rng(seed)
        self.omega = rng.uniform(.2, .5)
        self.offset = rng.uniform(.54, .65, 2)
        theta = rng.uniform(0, 2*np.pi, 2)
        self.directions = np.column_stack((np.cos(theta), np.sin(theta)))
        self.ports = src.PORTS.copy()
        self.ports[:3] += rng.uniform(-.12, .12, (3, 2))

    def fields(self, z, w):
        r = torch.from_numpy(self.offset) + .12*torch.tanh(2*z @ torch.from_numpy(self.directions.T))
        return self.omega*src.rotate(z), r*z, w @ torch.from_numpy(self.ports)


def advance(system, state, force):
    mid = state
    for _ in range(60):
        drag = system.offset + .12*np.tanh(2*mid @ system.directions.T)
        rot = np.stack((-mid[..., 1], mid[..., 0]), axis=-1)*system.omega
        new = state + .25*(rot - drag*mid + force)
        if np.max(np.abs(new-mid)) < 1e-13:
            return 2*new-state, new
        mid = new
    raise ArithmeticError('NumPy midpoint did not converge')


def generate(system, seed, n=128):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-.6, .6, (n, 2))
    past = rng.uniform(-1., 1., (n, 6, 4))
    w = rng.uniform(-1., 1., (n, 4))*np.resize(LEVELS, n)[:, None]
    y = []
    for t in range(18):
        force = (past[:, t] if t < 6 else w) @ system.ports
        for _ in range(2):
            x, _ = advance(system, x, force)
        if t == 5:
            origin = x.copy()
        y.append(x[:, 0])
    y = np.stack(y, axis=1)
    history = np.column_stack((y[:, :6], past.reshape(n, -1)))
    order = np.stack([rng.permutation(4) for _ in range(n)])
    return tuple(torch.from_numpy(a) for a in (history, w, y[:, 6:])), (torch.from_numpy(origin), order)


def gates(z, direction):
    s = np.sum(z*z, axis=-1, keepdims=True)
    u = np.tanh(2*(z @ direction))[..., None]
    return dict(source=s/(.2+s),
                directional=s/(.35+s)*np.concatenate((1+u, 1-u), axis=-1)/2,
                localized=.6*s/(.15+s)**2)


def corners(n):
    return np.array(list(product((-.8, .8), repeat=n)))


def increments(z, weights, corner):
    p = np.stack((-z[..., 1], z[..., 0]), axis=-1)
    s = np.sum(z*z, axis=-1, keepdims=True)
    skew = (weights @ corner)[..., None, None]*np.array([[0., -1.], [1., 0.]])
    ratios = weights/np.where(s == 0, 1., s)
    outer = p[..., None]*z[..., None, :]
    drag = (ratios @ corner)[..., None, None]*(outer + outer.swapaxes(-2, -1))
    drag += 3*(ratios @ abs(corner))[..., None, None]*p[..., None]*p[..., None, :]
    return skew, drag


def reference(system, origin, w, order):
    # Separately construct the physical force for each labeled coalition.
    ports = (w.numpy()[..., None]*system.ports)[np.arange(len(w))[:, None], order]
    masks = np.array([[int(bool(mask & (1 << k))) for k in range(4)] for mask in range(16)])
    forces = np.einsum('mk,nkj->mnj', masks, ports)
    x = np.broadcast_to(origin.numpy(), forces.shape)
    totals = {k: 0. for k in FAMILIES}
    saved = {k: [] for k in FAMILIES}
    for step in range(1, 25):
        x, z = advance(system, x, forces)
        for name, weights in gates(z, system.directions[0]).items():
            points = corners(weights.shape[-1])
            # Structural checks on the complete diagonal (full coalition).
            for point in points:
                dj, dr = increments(z[-1], weights[-1], point)
                if (np.max(abs((dj-dr) @ z[-1, ..., None])) >= 1e-8
                        or np.min(np.linalg.eigvalsh(dr)) <= -.243):
                    raise ArithmeticError('inadmissible structural perturbation')
            totals[name] += -.5*z[..., 1, None]*(system.omega + weights @ points.T)
            if step in (2, 12, 24):
                saved[name].append(totals[name].copy())
    result = {}
    for name, games in saved.items():
        values = np.stack(games, axis=2)
        phi = order_average(values.reshape(16, -1)).reshape(4, *values.shape[1:]).swapaxes(0, 1)
        result[name] = np.minimum(phi.max(-1), -phi.min(-1))
    return result


def paired(rows, rival, draws):
    diff = np.array([[r['structural']['sensitivity']-r[rival]['sensitivity'],
                      r[rival]['false_positive']-r['structural']['false_positive']] for r in rows])
    interval = np.quantile(diff[draws].mean(axis=1), [.025, .975], axis=0)
    return dict(n=len(rows), mean=diff.mean(0).tolist(), lower=interval[0].tolist(),
                upper=interval[1].tolist(), joint_wins=int((diff > 0).all(1).sum()))


def digest(name):
    return hashlib.sha256((HERE/name).read_bytes()).hexdigest()


def reconstruct(start):
    if digest('results_v4b2.json') != SOURCE_DIGEST:
        raise ValueError('source record changed')
    record = json.loads((HERE/'results_v4b2.json').read_text())
    for name, expected in record['hashes'].items():
        if digest(name) != expected:
            raise ValueError(f'frozen source changed: {name}')
    train = src.simulate(42701, 2048)
    val = src.simulate(42702, 64)
    test, (origin, order) = src.simulate(42703, 128, reference=True)
    ref, _ = src.game(src.Teacher(), origin, test[1], order)
    models, fits = [], []
    maximum = 0.
    for row in record['seeds']:
        seed = row['seed']
        if seed not in record['admitted']:
            continue
        model = src.fit(seed, train).requires_grad_(False)
        for data, key in [(val, 'validation_rmse'), (test, 'test_rmse')]:
            maximum = max(maximum, abs(src.rmse(src.forecast(model, data))-row[key]))
        models.append(model)
        fits.append(src.game(model, test[0], test[1], order)[0])
        elapsed = time.monotonic()-start
        print(f'Replayed seed {seed}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
        if elapsed*6/len(models) >= 850:
            raise RuntimeError('source reconstruction exceeds budget')
    replay = src.screens(ref, np.stack(fits), order)
    for key, values in record['cells'].items():
        delta = np.abs(np.asarray(replay['cells'][key])-np.asarray(values))
        if not np.isfinite(delta).all():
            raise ArithmeticError('nonfinite source scores')
        maximum = max(maximum, float(delta.max()))
    if maximum >= 1e-8 or len(models) != 6:
        raise ArithmeticError(f'source mismatch: {maximum}')
    return models, maximum


def evaluate(i, models):
    system = System(43800+i)
    data, (origin, order) = generate(system, 43900+i)
    hist, w, y = data
    torch.testing.assert_close(src.predict(system, origin, w, 12), y, rtol=0, atol=1e-8)
    oracle, checks = src.game(system, origin, w, order)
    fits, errors = [], []
    for model in models:
        phi, diag = src.game(model, hist, w, order)
        fits.append(phi)
        errors.append(src.forecast(model, data))
        checks = {k: max(v, diag[k]) for k, v in checks.items()}
    source = src.screens(oracle, np.stack(fits), order)
    cells = source['cells']
    scores = {name: np.array(cells[name]) for name in METHODS[:-1]}
    scores['ideal_input'] = np.array(cells['oracle_margin'])
    # Fix all decisions once, before computing any transfer labels.
    decisions = {name: src.top(values, .5) for name, values in scores.items()}
    idx = tuple(np.array(cells['indices']).T)
    margins = reference(system, origin, w, order)
    oracle_error = float(np.max(abs(margins['source'][idx]-scores['ideal_input'])))
    if not np.isfinite(oracle_error) or oracle_error >= 1e-8:
        raise ArithmeticError(f'system {i}: reference mismatch')
    stratify = {f'month_{h}': idx[2] == j for j, h in enumerate(src.HORIZONS)}
    stratify.update({f'scale_{level}': idx[0] % 4 == j for j, level in enumerate(LEVELS)})
    by_family = {}
    for name, margin in margins.items():
        truth = margin[idx]
        if not np.isfinite(truth).all():
            raise ArithmeticError('invalid reference')
        sign, pred = np.array(cells['oracle_sign']), np.array(cells['predicted_J'])
        ambiguous, stable = truth > src.EPS, truth < -src.EPS
        strata = {}
        for key, select in stratify.items():
            strata[key] = {}
            for method, held in decisions.items():
                stats = src.score(truth[select], sign[select], pred[select], held[select])
                strata[key][method] = [stats['sensitivity'], stats['false_positive']]
        by_family[name] = dict(ambiguous=int(ambiguous.sum()), stable=int(stable.sum()),
                               unresolved=int((~(ambiguous | stable)).sum()), strata=strata,
                               methods={k: src.score(truth, sign, pred, held)
                                        for k, held in decisions.items()})
    return dict(system=i, rmse=src.rmse(torch.stack(errors).mean(0)), checks=checks,
                oracle_error=oracle_error, output_mae=source['output_mae'], families=by_family)


def average(values):
    valid = [x for x in values if x is not None]
    return dict(n=len(valid), mean=float(np.mean(valid)) if valid else None)


def aggregate(results):
    summary = {}
    for family in FAMILIES:
        rows = [r['families'][family] for r in results]
        valid = [r['methods'] for r in rows if min(r['ambiguous'], r['stable']) >= 30]
        means = {m: {k: average([r[m][k] for r in valid])
                     for k in ('sensitivity', 'false_positive', 'stable_error')} for m in METHODS}
        strata = {key: {m: [average([r['strata'][key][m][i] for r in rows]) for i in (0, 1)]
                        for m in METHODS} for key in rows[0]['strata']}
        contrasts = {}
        if valid:
            draws = np.random.default_rng(44001).integers(len(valid), size=(10000, len(valid)))
            contrasts = {m: paired(valid, m, draws) for m in ('spread', 'magnitude')}
        summary[family] = dict(n=len(valid), means=means, gains=contrasts, strata=strata)
    return summary


if __name__ == '__main__':
    torch.set_num_threads(1)
    start = time.monotonic()
    ensemble, discrepancy = reconstruct(start)
    print(f'Source replay error: {discrepancy}', file=sys.stderr, flush=True)
    systems = []
    for i in range(12):
        systems.append(evaluate(i, ensemble))
        elapsed = time.monotonic()-start
        print(f'System {i}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
        if elapsed > 890:
            raise RuntimeError('local pilot budget exhausted')
    print(json.dumps(dict(systems=systems, summary=aggregate(systems), replay_error=discrepancy,
                          hashes={f: digest(f) for f in ('PREREG_v4b3.md', 'evaluate_v4b3.py',
                                                        'test_v4a.py', 'results_v4b2.json')}),
                     allow_nan=False))
