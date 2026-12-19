"""v4b.7 — calibrate selective internal signs on disjoint synthetic systems."""
import json
import sys
import time

import numpy as np
import torch

import evaluate_v4b6 as pilot
from evaluate_v4b6 import old, fine, prev, src

BASELINE = (6, 6, .01)
GRID = [(k, q, t) for k in range(3, 7) for q in range(k//2+1, k+1)
        for t in (.01, .025, .05, .10, .20, .40)]
PORTS = ('port1', 'port2', 'port3', 'null')
POLICIES = ('unanimous', 'pooled', 'stratified')


def block_seeds(b):
    base = 48000 + 1000*b
    return [base, base+1, *range(base+10, base+16),
            *(base+j+i for j in (100, 200, 300, 400) for i in range(12))]


def vote(estimates, rule):
    """Fit axis is always penultimate, sorted on source validation only."""
    if rule is None:
        return np.zeros(estimates.shape[:-2] + estimates.shape[-1:], dtype=int)
    k, q, t = rule
    top = estimates[..., :k, :]
    pos = (top > t).sum(-2) >= q
    neg = (top < -t).sum(-2) >= q
    return pos.astype(int) - neg.astype(int)


def guard(unsupported, issued):
    if issued.min() < 10:
        return None
    b, total = len(issued), issued.sum()
    rate = unsupported.sum()/total
    se = np.sqrt(b/(b-1)*np.sum((unsupported-rate*issued)**2))/total
    return float(rate+1.645*se)


def select(estimates, truth, mask):
    """Calibration only: select the best-supported rule by the frozen ordering."""
    accepted = []
    for rule in GRID:
        pred = vote(estimates, rule)
        active = mask & (pred != 0)
        n = active.sum(1)
        u = (active & (pred*truth <= src.EPS)).sum(1)
        upper = guard(u, n)
        if upper is not None and upper <= .10:
            accepted.append((int(n.sum()), -upper, rule, int(u.sum())))
    if not accepted:
        return dict(rule=None, qualified=0)
    count, bound, rule, errors = max(accepted)
    return dict(rule=rule, qualified=len(accepted), issued=count, unsupported=errors,
                calibration_risk=errors/count, screen=-bound)


def system(models, plant_seed, path_seed):
    plant = pilot.Plant('main', plant_seed)
    (history, w, y), origin, order = pilot.generate(plant, path_seed, 64)
    runs = [pilot.game(net, history, w, order) for net in models]
    intervals = fine.hull([g[1] for g in runs])
    signs = fine.signs(intervals)
    estimates = np.stack([g[0][..., 1]+g[0][..., 2] for g in runs])
    fine.check(estimates, np.stack([g[0][..., 0]-g[0][..., 3] for g in runs]))
    oracle, endpoints = pilot.reference(plant, origin, w, order)
    verified, corners, yy = pilot.game(plant, origin, w, order)
    fine.check(verified, oracle)
    fine.check(corners, endpoints)
    fine.check(yy, y[:, [0, 5, 11]].numpy())
    active = src.active_cells(order)
    fine.check(oracle[~active], 0.)
    control = fine.counts(endpoints[active], signs[active], intervals[active])
    physical = np.broadcast_to(order[..., None], signs.shape)
    horizons = np.broadcast_to(src.HORIZONS, signs.shape)
    return dict(x=estimates.reshape(6, -1), y=(oracle[..., 1]+oracle[..., 2]).ravel(),
                eligible=(signs == 0).ravel(), port=physical.ravel(), h=horizons.ravel(),
                fine=control, rmse=float(np.sqrt(np.mean((np.mean([g[2] for g in runs], 0)-yy)**2))))


def calibrate(systems):
    x, y, eligible, port = [np.stack([r[key] for r in systems]) for key in ('x', 'y', 'eligible', 'port')]
    pooled = select(x, y, eligible & (port != 3))
    choices = {name: select(x, y, eligible & (port == i)) for i, name in enumerate(PORTS)}
    return dict(pooled=pooled, stratified=choices)


def evaluate_rule(values, eligible, y, rule):
    pred = vote(values, rule)*eligible
    kept = pred != 0
    record = old.tally(eligible, kept, pred, y)
    other, selected = old.matched(values.mean(0), eligible, int(kept.sum()))
    record.update(matched_released=int(selected.sum()),
                  matched_correct=int(np.sum(selected & (other*y > src.EPS))))
    return record


def combine(rows):
    summed = {k: sum(r[k] for r in rows) for k in
              ('eligible', 'released', 'correct', 'opposite', 'near_zero', 'matched_correct')}
    n, count, ok = summed['eligible'], summed['released'], summed['correct']
    return dict(**summed, coverage=old.ratio(count, n), recovery=old.ratio(ok, n),
                unsupported=old.ratio(count-ok, count),
                matched_unsupported=old.ratio(count-summed['matched_correct'], count))


def evaluate(data, chosen):
    x, y = data['x'], data['y']
    out = dict(fine=data['fine'], rmse=data['rmse'])
    for policy in POLICIES:
        results, periods = {}, {}
        for i, name in enumerate(PORTS):
            rule = {'unanimous': BASELINE, 'pooled': chosen['pooled']['rule'],
                    'stratified': chosen['stratified'][name]['rule']}[policy]
            mask = data['eligible'] & (data['port'] == i)
            results[name] = evaluate_rule(x, mask, y, rule)
            for h in src.HORIZONS:
                local = mask & (data['h'] == h)
                pred = vote(x, rule)*local
                periods[f'{name}_h{h}'] = old.tally(local, pred != 0, pred, y)
        results['all'] = combine([results[p] for p in PORTS[:3]])
        results['periods'] = periods
        out[policy] = results
    return out


def aggregate(systems):
    out = {}
    for policy in POLICIES:
        groups = {}
        for name in (*PORTS, 'all'):
            rows = [s[policy][name] for s in systems]
            total = combine(rows)
            risks = [r['unsupported'] for r in rows if r['unsupported'] is not None]
            total.update(evaluable=len(risks), above_limit=sum(r > .10 for r in risks))
            groups[name] = total
        out[policy] = groups
    return out


def interval(values):
    valid = np.array([x for x in values if x is not None])
    if not len(valid):
        return dict(n=0, mean=None, ci=None)
    draws = np.random.default_rng(53501).integers(len(valid), size=(10000, len(valid)))
    return dict(n=len(valid), mean=float(valid.mean()),
                ci=np.quantile(valid[draws].mean(1), [.025,.975]).tolist())


def summary(blocks):
    out = {}
    for name in (*PORTS, 'all'):
        by_policy = {}
        for policy in POLICIES:
            results = [b['summary'][policy][name] for b in blocks]
            metrics = {k: interval([r[k] for r in results])
                       for k in ('coverage', 'recovery', 'unsupported', 'matched_unsupported')}
            metrics['delta_recovery'] = interval([
                r['recovery']-block['summary']['unanimous'][name]['recovery']
                for block, r in zip(blocks, results)])
            by_policy[policy] = metrics
        out[name] = by_policy
    return out


def run():
    start = time.monotonic()
    torch.set_num_threads(1)
    blocks = []
    for b in range(5):
        seeds = block_seeds(b)
        source = pilot.Plant('main')
        train = pilot.generate(source, seeds[0], 2048)[0]
        val = pilot.generate(source, seeds[1], 64)[0]
        fits = []
        for seed in seeds[2:8]:
            model, error = pilot.fit('main', seed, train, val)
            fits.append((error, seed, model))
            elapsed = time.monotonic()-start
            if len(fits) == 1 and b == 0:
                projected = elapsed*30 + 240
                print(f'First fit {elapsed:.1f}s; projected {projected:.1f}s', file=sys.stderr, flush=True)
                if projected > 900:
                    raise RuntimeError('projected local budget exceeded')
            if elapsed > 880:
                raise RuntimeError('local budget reached')
        fits.sort(key=lambda item: (item[0], item[1]))
        models = [f[2] for f in fits]

        def sample(split):
            begin = 8 + 24*split
            for i in range(12):
                if time.monotonic()-start > 885:
                    raise RuntimeError('local budget reached')
                yield system(models, seeds[begin+i], seeds[begin+12+i])

        chosen = calibrate(list(sample(0)))
        print(f'Block {b}: choices frozen at {time.monotonic()-start:.1f}s', file=sys.stderr, flush=True)
        tests = [evaluate(s, chosen) for s in sample(1)]
        blocks.append(dict(block=b, seeds=seeds, validation=[(seed, err) for err, seed, _ in fits],
                           selected=chosen, tests=tests, summary=aggregate(tests)))
        print(f'Block {b} complete at {time.monotonic()-start:.1f}s', file=sys.stderr, flush=True)
    files = ('PREREG_v4b7.md', 'evaluate_v4b7.py', 'evaluate_v4b6.py', 'evaluate_v4b5.py',
             'evaluate_v4b4.py', 'evaluate_v4b3.py', 'evaluate_v4b2.py', 'evaluate.py',
             'test_v4a.py', 'models.py')
    return dict(blocks=blocks, summary=summary(blocks), hashes={f: prev.digest(f) for f in files})


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
