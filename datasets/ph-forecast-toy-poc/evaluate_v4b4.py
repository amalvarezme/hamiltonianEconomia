"""v4b.4: exact family intervals and frozen synthetic transfer, no target training."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

import evaluate_v4b3 as prev
from evaluate_v4b3 import src

AXIS = np.array([1., 0.])
T = .4
LABELS = ('S', 'D', 'L')
TOL = 1e-8


def check(x, y):
    if not np.isfinite(x).all() or not np.isfinite(y).all() or np.max(np.abs(x-y)) >= TOL:
        raise ArithmeticError('numerical or reference mismatch')


def hull(intervals):
    arr = np.stack(intervals)
    return np.stack((arr[..., 0].min(0), arr[..., 1].max(0)), -1)


def shear_bounds(coef):
    """Range of (a + bt + ct²)/(1-t²). Derivative numerator b+2(a+c)t+bt²."""
    a, b, c = np.moveaxis(coef, -1, 0)
    s = a+c
    discr = s*s-b*b
    # Roots are reciprocal. Only the smaller absolute root can be in [-.4,.4].
    denom = s + np.copysign(np.sqrt(np.maximum(discr, 0)), s)
    root = np.divide(-b, denom, out=np.zeros_like(b), where=denom != 0)
    inside = np.where((discr >= 0) & (np.abs(root) <= T), root, 0.)
    def value(t):
        return (a+t*(b+c*t))/(1-t*t)
    vals = np.stack([value(-T), value(T), value(inside)])
    lo, hi = vals.min(0), vals.max(0)
    for t in np.linspace(-T, T, 41):
        y = value(t)
        if np.any((y < lo-TOL) | (y > hi+TOL)):
            raise ArithmeticError('grid not enclosed')
    return np.stack((lo, hi), -1)


def shear_terms(system, z):
    u, v = z[..., 0], z[..., 1]
    r = system.offset + .12*np.tanh(2*z @ system.directions.T)
    d = (r[..., 1]-r[..., 0])/2
    omega = system.omega
    coef = -np.stack((omega*v, omega*u+d*v, d*u), -1)
    # Independent direct factorization at multiple shear values on full paths.
    field = np.zeros((*z[-1].shape, 2))
    field[:, 0, 0], field[:, 1, 1] = -r[-1, :, 0], -r[-1, :, 1]
    field[:, 0, 1], field[:, 1, 0] = -omega, omega
    for t in (-T, -.1, 0., .1, T):
        metric = np.array([[1., t], [t, 1.]])
        f = field @ np.linalg.inv(metric)
        j, resistance = (f-f.mT)/2, -(f+f.mT)/2
        if np.linalg.eigvalsh(resistance).min() <= 0:
            raise ArithmeticError('nonpositive resistance')
        check((j-resistance) @ metric, field)
        check(((j @ metric) @ z[-1, :, :, None])[:, 0, 0],
              coef[-1] @ np.array([1., t, t*t])/(1-t*t))
    return coef


def references(system, origin, w, order):
    """Independent oracle: enumerate game corners and all 24 insertion orders."""
    ports = (w.numpy()[..., None]*system.ports)[np.arange(len(w))[:, None], order]
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    forces = np.einsum('mk,nkj->mnj', bits, ports)
    x = np.broadcast_to(origin.numpy(), forces.shape)
    total, snaps = 0., []
    for step in range(1, 25):
        x, z = prev.advance(system, x, forces)
        fields = [shear_terms(system, z)]
        for family in prev.FAMILIES:
            weights = prev.gates(z, AXIS)[family]
            rates = system.omega + weights @ prev.corners(weights.shape[-1]).T
            fields.append(-z[..., 1, None]*rates)
        total = total + src.DT*np.concatenate(fields, -1)
        if step in (2, 12, 24):
            snaps.append(total)
    values = np.stack(snaps, axis=2)
    phi = prev.order_average(values.reshape(16, -1)).reshape(4, *values.shape[1:]).swapaxes(0, 1)
    result = {'X': shear_bounds(phi[..., :3])}
    for key, endpoints in zip(LABELS, np.split(phi[..., 3:], [2, 6], axis=-1)):
        result[key] = np.stack((endpoints.min(-1), endpoints.max(-1)), -1)
        check(result[key].mean(-1), phi[..., 0])
    result['U'] = hull([result[k] for k in LABELS])
    result['expanded'] = hull([result['U'], result['X']])
    return result


@torch.no_grad()
def envelopes(models, inputs, w, order):
    """Each gate has a shared coefficient across time and coalitions, not a per-step adversary."""
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    masks = torch.from_numpy(bits[:, np.argsort(order, axis=1)])
    paths = (w[None]*masks).reshape(-1, 4)
    intervals = {key: [] for key in LABELS}
    for model in models:
        base, _ = src.game(model, inputs, w, order)
        x = model.initial(inputs) if isinstance(model, src.Student) else inputs
        x = x.repeat(16, 1)
        acc, snaps = 0., []
        for step in range(1, 25):
            xp, _ = model.substep(x, paths, src.DT)
            z = ((x+xp)/2).numpy()
            gates = prev.gates(z, AXIS)
            acc = acc - src.DT*z[:, 1, None]*np.concatenate([gates[k] for k in prev.FAMILIES], -1)
            x = xp
            if step in (2, 12, 24):
                snaps.append(acc.reshape(16, len(w), 4))
        values = np.stack(snaps, 2)
        slopes = src.exact_shapley(values.__getitem__, 4).swapaxes(0, 1)
        check(slopes[..., 0], base[..., 2])
        center = base[..., 1]
        for key, group in zip(LABELS, np.split(slopes, [1, 3], axis=-1)):
            radius = src.BOUND*np.abs(group).sum(-1)
            intervals[key].append(np.stack((center-radius, center+radius), -1))
    result = {k: hull(v) for k, v in intervals.items()}
    result['U'] = hull(list(result.values()))
    return result


def signs(interval):
    return (interval[..., 0] > src.EPS).astype(int) - (interval[..., 1] < -src.EPS).astype(int)


def decisions(intervals):
    out = {key: signs(value) for key, value in intervals.items()}
    lower, upper = intervals['S'].T
    rank = np.argsort(-np.maximum(lower, -upper), kind='stable')
    keep = rank[:np.count_nonzero(out['U'])]
    out['matched'] = np.zeros_like(out['S'])
    out['matched'][keep] = out['S'][keep]
    if np.count_nonzero(out['matched']) != len(keep) or np.any((out['U'] != 0) & (out['U'] != out['S'])):
        raise AssertionError('non-nested reports or unmatched coverage')
    return out


def counts(truth, prediction, interval):
    sign = signs(truth)
    ambiguous = (truth[:, 0] < -src.EPS) & (truth[:, 1] > src.EPS)
    stable, report = sign != 0, prediction != 0
    inside = (truth[:, 0] >= interval[:, 0]-TOL) & (truth[:, 1] <= interval[:, 1]+TOL)
    n = lambda mask: int(np.count_nonzero(mask))
    return dict(cells=len(sign), stable=n(stable), ambiguous=n(ambiguous),
                unresolved=n(~(ambiguous | stable)), released=n(report),
                correct=n(stable & (prediction == sign)), wrong=n(stable & (prediction != sign) & report),
                ambiguous_out=n(ambiguous & report), unresolved_out=n(~(ambiguous | stable) & report),
                contained=n(inside))


def rates(c):
    def ratio(num, den):
        return num/den if den else None
    return dict(release=ratio(c['released'], c['cells']),
                leakage=ratio(c['ambiguous_out'], c['ambiguous']),
                retention=ratio(c['correct'], c['stable']),
                unsupported=ratio(c['released']-c['correct'], c['released']),
                containment=ratio(c['contained'], c['cells']))


def evaluate(i, ensemble):
    system = prev.System(44800+i)
    data, (origin, order) = prev.generate(system, 44900+i)
    history, w, y = data
    active = src.active_cells(order)
    estimates = {k: v[active] for k, v in envelopes(ensemble, history, w, order).items()}
    pred = decisions(estimates)
    # Labels and true states enter only after the reporting decisions are fixed.
    check(src.predict(system, origin, w, 12).numpy(), y.numpy())
    ref = references(system, origin, w, order)
    teacher, _ = src.game(system, origin, w, order)
    check(ref['S'].mean(-1), teacher[..., 1])
    check(np.minimum(ref['S'][..., 1], -ref['S'][..., 0]), src.margin(teacher))
    for interval in (*estimates.values(), *ref.values()):
        if not np.all(np.isfinite(interval)) or np.any(interval[..., 0] > interval[..., 1]):
            raise ArithmeticError('invalid interval')
    lost = (signs(ref['U'][active]) != 0) & (signs(ref['expanded'][active]) == 0)
    totals = {}
    horizons = np.nonzero(active)[2]
    for key in ('U', 'X', 'expanded'):
        truth = ref[key][active]
        totals[key] = {}
        for method, out in pred.items():
            interval = estimates['S' if method == 'matched' else method]
            record = counts(truth, out, interval)
            splits = {}
            for j, h in enumerate(src.HORIZONS):
                ix = horizons == j
                splits[h] = counts(truth[ix], out[ix], interval[ix])
            totals[key][method] = dict(counts=record, rates=rates(record), horizons=splits)
    # Persist the first game's active intervals to illustrate the reporting unit.
    examples = [dict(driver=int(k), horizon=h,
                     fitted={key: bounds[3*pos+j].tolist() for key, bounds in estimates.items()},
                     reference={key: ref[key][0, k, j].tolist() for key in totals})
                for pos, k in enumerate(np.flatnonzero(active[0, :, 0]))
                for j, h in enumerate(src.HORIZONS)]
    return dict(system=i, results=totals, lost_stability=int(lost.sum()),
                released_despite_loss=int(np.count_nonzero(pred['U'][lost])), examples=examples)


def aggregate(rows):
    def mean(values):
        valid = [x for x in values if x is not None]
        return dict(n=len(valid), mean=float(np.mean(valid)) if valid else None)

    def paired(values):
        valid = np.array([a-b for a, b in values if a is not None and b is not None])
        if not len(valid):
            return dict(n=0, mean=None, interval=None)
        draws = np.random.default_rng(45001).integers(len(valid), size=(10000, len(valid)))
        ci = np.quantile(valid[draws].mean(1), [.025, .975])
        return dict(n=len(valid), mean=float(valid.mean()), interval=ci.tolist())

    out = {}
    for kind in ('U', 'X', 'expanded'):
        records = [row['results'][kind] for row in rows]
        methods = {}
        for name in records[0]:
            sample = [row[name] for row in records]
            totals = {k: sum(x['counts'][k] for x in sample) for k in sample[0]['counts']}
            averages = {k: mean([x['rates'][k] for x in sample]) for k in sample[0]['rates']}
            methods[name] = dict(totals=totals, macro=averages)
        contrasts = {}
        for key in ('release', 'leakage', 'retention', 'unsupported'):
            a, b = ('matched', 'U') if key == 'unsupported' else ('U', 'S')
            contrasts[f'{a}_minus_{b}_{key}'] = paired(
                [(r[a]['rates'][key], r[b]['rates'][key]) for r in records])
        out[kind] = dict(methods=methods, contrasts=contrasts)
    return out


def run():
    torch.set_num_threads(1)
    started = time.monotonic()
    upstream = json.loads(Path(__file__).with_name('results_v4b3.json').read_text())
    for name, sha in upstream['hashes'].items():
        if prev.digest(name) != sha:
            raise ValueError(f'v4b.3 dependency changed: {name}')
    ensemble, discrepancy = prev.reconstruct(started)
    print(f'Source replay discrepancy: {discrepancy}', file=sys.stderr, flush=True)
    rows = []
    for i in range(16):
        rows.append(evaluate(i, ensemble))
        elapsed = time.monotonic()-started
        print(f'System {i}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
        if elapsed >= 890:
            raise RuntimeError('local pilot budget reached')
    return dict(replay_error=discrepancy, systems=rows, summary=aggregate(rows),
                hashes={name: prev.digest(name) for name in ('evaluate_v4b4.py', 'PREREG_v4b4.md',
                                                           'results_v4b3.json')})


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
