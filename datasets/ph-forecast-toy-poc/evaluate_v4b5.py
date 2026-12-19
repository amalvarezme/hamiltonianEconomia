"""v4b.5: conditional recovery of the internal SHAP sum on withheld fine signs."""
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

import evaluate_v4b4 as fine
from evaluate_v4b4 import prev, src


REPLAY = 'ecca692ee6385b55b54e7647f80620e29fa834568c1f42c9267d5e5d8a9defa9'
PROXIES = ('negative_port', 'output', 'random_internal')


def direct_formula(ports, w, order):
    """Constant input, fixed port matrix and a linear first-coordinate readout."""
    effect = np.take_along_axis(w.numpy()*ports[:, 0], order, axis=1)
    return effect[..., None]*np.array(src.HORIZONS)


def oracle(system, origin, w, order):
    """Compute the grouped field directly, without the learned models or split."""
    ports = (w.numpy()[..., None]*system.ports)[np.arange(len(w))[:, None], order]
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    forces = np.einsum('mk,nkj->mnj', bits, ports)
    x = np.broadcast_to(origin.numpy(), forces.shape)
    total, snapshots = 0., []
    for step in range(1, 25):
        x, mid = prev.advance(system, x, forces)
        r = system.offset[0]+.12*np.tanh(2*(mid @ system.directions[0]))
        total = total + src.DT*(-system.omega*mid[..., 1] - r*mid[..., 0])
        if step in (2, 12, 24):
            snapshots.append(np.stack((total, x[..., 0]), -1))
    games = np.stack(snapshots, axis=2)
    phi = prev.order_average(games.reshape(16, -1)).reshape(4, *games.shape[1:]).swapaxes(0, 1)
    direct = direct_formula(system.ports, w, order)
    fine.check(phi[..., 1]-direct, phi[..., 0])
    return phi[..., 0], direct


def consensus(values):
    return fine.signs(np.stack((values.min(0), values.max(0)), -1))


def choose(fine_sign, j, signed_drag, direct):
    eligible = fine_sign == 0
    internal = consensus(j + signed_drag)*eligible
    external = consensus(direct)*eligible
    return dict(eligible=eligible, internal=internal, external=external,
                pair=(internal != 0) & (external != 0))


def matched(values, eligible, budget):
    idx = np.flatnonzero(eligible)
    selected = idx[np.argsort(-np.abs(values[idx]), kind='stable')[:budget]]
    out = np.zeros(len(values), dtype=int)
    out[selected] = np.sign(values[selected]).astype(int)
    keep = np.zeros_like(eligible)
    keep[selected] = True
    return out, keep


def ratio(n, d):
    return n/d if d else None


def tally(eligible, released, prediction, reference):
    """Reference and prediction may have two columns for simultaneous claims."""
    if np.any(released & ~eligible):
        raise AssertionError('fine and coarse releases overlap')
    ref = reference.reshape(len(eligible), -1)
    pred = prediction.reshape(len(eligible), -1)
    material = np.abs(ref) > src.EPS
    agreement = pred*np.sign(ref)
    right = np.all(material & (agreement > 0), axis=1)
    # In a pair, an opposite material sign takes priority over a small second term.
    opposite = np.any(material & (agreement < 0), axis=1)
    near = ~opposite & ~np.all(material, axis=1)
    n, k = int(eligible.sum()), int(released.sum())
    ok = int((right & released).sum())
    return dict(eligible=n, released=k, correct=ok, opposite=int((opposite & released).sum()),
                near_zero=int((near & released).sum()),
                zero_prediction=int((~(right | opposite | near) & released).sum()),
                coverage=ratio(k, n), recovery=ratio(ok, n), unsupported=ratio(k-ok, k))


def assess(fine_sign, fits, active):
    """All learned decisions and proxy rankings are frozen before oracle scoring."""
    phi = fits[:, active, :]
    choice = choose(fine_sign, phi[..., 1], phi[..., 3], phi[..., 4])
    budget = int(np.count_nonzero(choice['internal']))
    choice['negative_port'] = matched(-phi[..., 4].mean(0), choice['eligible'], budget)
    choice['output'] = matched(phi[..., 0].mean(0), choice['eligible'], budget)
    choice['mean'] = (phi[..., 1]+phi[..., 3]).mean(0)
    return choice


def evaluate(i, offset, models, prior=None):
    system = prev.System(offset+i)
    (hist, w, _), (origin, order) = prev.generate(system, offset+100+i)
    active = src.active_cells(order)
    bounds = fine.envelopes(models, hist, w, order)['U'][active]
    fine_sign = fine.signs(bounds)
    fits = []
    for model in models:
        phi, _ = src.game(model, hist, w, order)
        fine.check(phi[..., 4], direct_formula(model.ports.detach().numpy(), w, order))
        fine.check(phi[..., 1]+phi[..., 3], phi[..., 0]-phi[..., 4])
        fits.append(phi)
    fits = np.stack(fits)
    choice = assess(fine_sign, fits, active)
    eligible = choice['eligible']
    internal, external = choice['internal'], choice['external']
    released = internal != 0
    null = consensus(fits[:, ~active, 1]+fits[:, ~active, 3])

    # No ground truth enters the fitted gate or the fallback.
    truth, direct = oracle(system, origin, w, order)
    teacher, _ = src.game(system, origin, w, order)
    fine.check(direct, teacher[..., 4])
    fine.check(truth, teacher[..., 1]+teacher[..., 3])
    truth, direct = truth[active], direct[active]
    ref = fine.references(system, origin, w, order)
    port = np.broadcast_to(order[..., None], active.shape)[active]
    horizons = np.nonzero(active)[2]
    original = {}
    for family in ('U', 'expanded'):
        target = ref[family][active]
        original[family] = fine.counts(target, fine_sign, bounds)
        if prior is not None:
            expected = prior['results'][family]['U']
            if original[family] != expected['counts']:
                raise AssertionError('v4b.4 release counts changed')
            for j, h in enumerate(src.HORIZONS):
                mask = horizons == j
                if fine.counts(target[mask], fine_sign[mask], bounds[mask]) != expected['horizons'][str(h)]:
                    raise AssertionError('v4b.4 horizon counts changed')

    methods = dict(internal=tally(eligible, released, internal, truth),
                   pair=tally(eligible, choice['pair'], np.column_stack((internal, external)),
                              np.column_stack((truth, direct))))
    for key in PROXIES[:2]:
        # Use the same ordering even if a selected proxy is exactly zero.
        pred, keep = choice[key]
        methods[key] = tally(eligible, keep, pred, truth)
    # Expected unsupported share of a uniform fixed-size subset of eligible cells.
    random_rule = tally(eligible, eligible, np.sign(choice['mean']), truth)
    methods['random_internal'] = dict(budget=int(released.sum()),
                                      unsupported=random_rule['unsupported'] if released.any() else None)
    strata = {f'month_{h}': horizons == j for j, h in enumerate(src.HORIZONS)}
    strata.update({f'port_{k+1}': port == k for k in range(3)})
    splits = {name: tally(eligible[m], released[m], internal[m], truth[m]) for name, m in strata.items()}
    return dict(system=i, original=original, methods=methods, strata=splits, null_cells=null.size,
                null_signs=int(np.count_nonzero(null)),
                mean_abs_truth=float(np.abs(truth[released]).mean()) if released.any() else None,
                internal_mae=float(np.abs(choice['mean'][released]-truth[released]).mean())
                if released.any() else None)


def interval(values):
    x = np.array([a for a in values if a is not None])
    if not len(x):
        return dict(n=0, mean=None, ci=None)
    idx = np.random.default_rng(46001).integers(len(x), size=(10000, len(x)))
    return dict(n=len(x), mean=float(x.mean()),
                ci=np.quantile(x[idx].mean(1), [.025, .975]).tolist())


def aggregate(rows):
    summary = {}
    for method in ('internal', 'pair', *PROXIES):
        scores = [row['methods'][method] for row in rows]
        metrics = ('unsupported',) if method == 'random_internal' else ('coverage', 'recovery', 'unsupported')
        summary[method] = {k: interval([s[k] for s in scores]) for k in metrics}
        if method in PROXIES:
            diffs = [(s['unsupported'], row['methods']['internal']['unsupported'])
                     for row, s in zip(rows, scores)]
            summary[method]['gain'] = interval([a-b for a, b in diffs if None not in (a, b)])
    for key in ('mean_abs_truth', 'internal_mae'):
        summary[key] = interval([row[key] for row in rows])
    return dict(summary=summary, systems=rows)


def run():
    torch.set_num_threads(1)
    start = time.monotonic()
    if prev.digest('results_v4b4.json') != REPLAY:
        raise ValueError('v4b.4 record changed')
    old = json.loads(Path(__file__).with_name('results_v4b4.json').read_text())
    for name, sha in old['hashes'].items():
        if prev.digest(name) != sha:
            raise ValueError(f'v4b.4 dependency changed: {name}')
    ensemble, discrepancy = prev.reconstruct(start)
    result = dict(replay_error=discrepancy,
                  hashes={f: prev.digest(f) for f in ('PREREG_v4b5.md','evaluate_v4b5.py','results_v4b4.json')})
    for cohort, offset in [('replay', 44800), ('fresh', 45800)]:
        rows = []
        for i in range(16):
            prior = old['systems'][i] if cohort == 'replay' else None
            rows.append(evaluate(i, offset, ensemble, prior))
            elapsed = time.monotonic() - start
            print(f'{cohort} {i}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
            if elapsed > 890:
                raise RuntimeError('local pilot budget reached')
        result[cohort] = aggregate(rows)
    return result


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
