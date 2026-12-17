"""Frozen v5 selector on the non-peer Eurostat panel (PANEL.md). Writes only to a fresh directory."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))

from Unemployment_Forecast import joint, releases  # noqa: E402
from Unemployment_Forecast_Full import linked  # noqa: E402

from diagnostic import _templates, compare, learn  # noqa: E402
from disclosure import _candidates, _update, choose, replay, support  # noqa: E402
from states import bounds, decided, signed, truth_labels  # noqa: E402

SOURCE = HERE.parents[1] / 'international-labour-flows/cells.csv.gz'
DIGEST = 'a49644d965676367db2d6cbc6491b05ef5ffbdc88455599a32acde58da4a4356'
POINTS, SIZES = 17, (9, 33)
COSTS = (0., .25, .5, 1.)
REPS, SEED = 10_000, 20261217
PERIODS = {'2015-20': (2015 * 4, 2021 * 4), '2021-22': (2021 * 4, 2023 * 4),
           '2023-26': (2023 * 4, releases.SPLITS['later'][1])}


def panel_keys(clean):
    """Eligible non-peer targets: complete tables at q-4 .. q inside the linked calendar."""
    first, end = releases.SPLITS['train'][0], releases.SPLITS['later'][1]
    return sorted((c, q) for c, q in clean if c not in releases.PEERS and first <= q < end
                  and all((c, lag) in clean for lag in range(q - 4, q)))


def suppressed(partial, country, before):
    """Cells this agency withheld in its own genuine releases dated strictly before `before`."""
    mask = np.zeros(9, dtype=bool)
    for (c, q), table in partial.items():
        if c == country and q < before:
            mask |= np.isnan(table).reshape(9)
    return mask


def grid(shown, box, points=POINTS):
    """The frozen selector's lexicographic score per cell and its fraction of resolving grid points."""
    labels = bounds(shown, box).label
    rows, cells = _candidates(shown, labels)
    resolved = np.zeros((len(shown), 9))
    directed = np.zeros((len(shown), 9))
    if len(rows):
        left, right = support(shown, box, rows, cells // 3)
        for j in range(points):
            value = left + (right - left) * ((j + 0.5) / points)
            cert = _update(shown, box, rows, cells, value)
            if not cert.valid.all():
                raise ArithmeticError("A hypothetical cell was outside its projected support")
            resolved[rows, cells] += decided(cert.label)
            directed[rows, cells] += signed(cert.label)
    score = np.zeros((len(shown), 9), dtype=int)
    score[rows, cells] = (points + 1) * resolved[rows, cells] + directed[rows, cells] + 1
    return score, resolved / points


def _pick(score):
    return np.where(score.max(1) > 0, score.argmax(1), -1)


def restricted(shown, box, allowed, points=POINTS):
    """The same rule over releasable cells only; no request when none is left."""
    score, _ = grid(shown, box, points)
    return _pick(np.where(allowed, score, 0))


def cost_aware(shown, box, price, points=POINTS, allowed=None):
    """Request the chosen cell only when its resolving fraction exceeds the price."""
    score, fraction = grid(shown, box, points)
    choice = _pick(score if allowed is None else np.where(allowed, score, 0))
    gain = fraction[np.arange(len(choice)), np.maximum(choice, 0)]
    return np.where((choice >= 0) & (gain > price), choice, -1)


def historical(shown, box, prefs):
    """diagnostic.compare's training-window cell per mask, on unresolved feasible rows only."""
    pick = np.array([prefs.get(key, int(key[0]) if key else -1) for key in _templates(shown)])
    return np.where(bounds(shown, box).label == '?', pick, -1)


def outcome(shown, box, actual, truth, choice):
    """Per-row request, correct, wrong and contradictory flags after one optional reveal."""
    before = bounds(shown, box).label
    after = before.copy()
    req = np.flatnonzero(choice >= 0)
    if len(req):
        cells = choice[req]
        if not np.isnan(shown.reshape(-1, 9)[req, cells]).all():
            raise AssertionError("Requested an already released cell")
        after[req] = _update(shown, box, req, cells, actual.reshape(-1, 9)[req, cells]).label
    reference = truth_labels(truth)
    eligible = before != 'invalid'
    claim = eligible & decided(after)
    return dict(eligible=eligible, requested=eligible & (choice >= 0), correct=claim & (after == reference),
                wrong=claim & (after != reference) & (reference != 'unknown'),
                incompatible=eligible & (after == 'invalid'))


def cluster_interval(gain, rows, reps=REPS, seed=SEED):
    """Country-cluster percentile bootstrap of a ratio of summed counts."""
    idx = np.random.default_rng(seed).integers(0, len(gain), size=(reps, len(gain)))
    lo, hi = np.quantile(gain[idx].sum(1) / rows[idx].sum(1), [.025, .975])
    return float(lo), float(hi)


def verdict(interval):
    lo, hi = interval
    return 'replicates' if lo > 0 else 'reverses' if hi < 0 else 'inconclusive'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def _write_csv(path, rows):
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def _slice(d, ix):
    box = tuple(x[ix] for x in d['box'])
    return d['shown'][ix], box, d['actual'][ix], d['truth'].numpy()[ix]


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    if digest(SOURCE) != DIGEST:
        raise ValueError("Unexpected release snapshot")
    ctx = linked.setup(SOURCE)
    train = linked.v4(ctx, 'train', mode='partial')
    prefs = learn(train['shown'], train['box'], train['actual'])
    keys = panel_keys(ctx['clean'])
    d = joint.data(ctx['clean'], ctx['partial'], keys, 'partial', ctx['band'])
    m = len(ctx['masks'])
    if len(d['keys']) != m * len(keys):
        raise AssertionError("Every template must apply to every window")
    shown, box, actual, truth = _slice(d, np.arange(len(d['keys'])))
    selected = choose(shown, box, POINTS)
    score, _ = grid(shown, box, POINTS)
    if not np.array_equal(_pick(score), selected):
        raise AssertionError("Grid score diverged from the frozen selector")
    allowed = np.array([~suppressed(ctx['partial'], c, q - 1) for c, q in d['keys']])
    choices = {'none': np.full(len(selected), -1), 'historical': historical(shown, box, prefs),
               'selected': selected, 'restricted': restricted(shown, box, allowed)}
    for size in SIZES:
        choices[f'selected_{size}'] = choose(shown, box, size)
    for price in COSTS:
        choices[f'cost_aware_{price}'] = cost_aware(shown, box, price)
        choices[f'restricted_cost_aware_{price}'] = cost_aware(shown, box, price, allowed=allowed)
    flags = {name: outcome(shown, box, actual, truth, c) for name, c in choices.items()}

    countries = sorted({c for c, _ in keys})
    groups = {('total', 'all'): np.ones(len(selected), dtype=bool)}
    groups.update({('country', c): np.array([k[0] == c for k in d['keys']]) for c in countries})
    groups.update({('period', p): np.array([a <= k[1] < b for k in d['keys']]) for p, (a, b) in PERIODS.items()})
    before = bounds(shown, box).label
    table, states = [], {}
    for (scope, name), ix in groups.items():
        sub = _slice(d, np.flatnonzero(ix))
        report = compare(*sub[:3], replay(*sub[:3], POINTS), sub[3], prefs)
        for policy, key in (('selected', 'policy'), ('historical', 'training')):
            if report[key]['correct'] != int(flags[policy]['correct'][ix].sum()):
                raise AssertionError("Outcome disagrees with diagnostic.compare")
        states[f'{scope}:{name}'] = dict(
            windows=len({k for k, i in zip(d['keys'], ix) if i}), rows=int(ix.sum()),
            infeasible=int((ix & (before == 'invalid')).sum()),
            direction=int((ix & signed(before)).sum()), zero=int((ix & (before == 'zero')).sum()),
            unresolved=int((ix & (before == '?')).sum()))
        for policy, f in flags.items():
            table.append(dict(scope=scope, group=name, policy=policy, eligible=int(f['eligible'][ix].sum()),
                              requested=int(f['requested'][ix].sum()), correct=float(f['correct'][ix].sum()),
                              wrong=int(f['wrong'][ix].sum()), incompatible=int(f['incompatible'][ix].sum())))
        for policy in ('uniform', 'oracle'):
            table.append(dict(scope=scope, group=name, policy=policy, eligible=int(flags['none']['eligible'][ix].sum()),
                              requested=int(flags['selected']['requested'][ix].sum()),
                              correct=float(report[policy]['correct']), wrong='',
                              incompatible=float(report[policy]['incompatible'])))

    def per_country(policy):
        return np.array([next(r['correct'] for r in table if (r['scope'], r['group'], r['policy'])
                              == ('country', c, policy)) for c in countries])

    rows = np.array([states[f'country:{c}']['rows'] - states[f'country:{c}']['infeasible'] for c in countries], float)
    estimands = {}
    for name, other in (('selected_vs_historical', 'historical'), ('selected_vs_uniform', 'uniform')):
        gain = per_country('selected') - per_country(other)
        ci = cluster_interval(gain, rows)
        estimands[name] = dict(estimate=float(gain.sum() / rows.sum()), ci95=list(ci), verdict=verdict(ci),
                               role='primary' if other == 'historical' else 'secondary')
    costs = []
    total = {r['policy']: r for r in table if r['scope'] == 'total'}
    for price in COSTS:
        for policy in ('none', 'historical', 'selected', 'restricted', f'cost_aware_{price}',
                       f'restricted_cost_aware_{price}'):
            r = total[policy]
            costs.append(dict(price=price, policy=policy.replace(f'_{price}', ''), requested=r['requested'],
                              correct=r['correct'], wrong=r['wrong'],
                              net=(r['correct'] - r['wrong'] - price * r['requested']) / r['eligible']))
    summary = dict(countries=countries, templates=m, states=states, estimands=estimands,
                   blocked_requests=int(((selected >= 0) & ~allowed[np.arange(len(selected)),
                                                                  np.maximum(selected, 0)]).sum()),
                   restricted_countries=sorted(c for c in countries if any(
                       suppressed(ctx['partial'], c, q - 1).any() for cc, q in keys if cc == c)))
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + '\n')
    _write_csv(out / 'groups.csv', table)
    _write_csv(out / 'costs.csv', costs)
    src = Path(linked.__file__).resolve().parents[1]
    used = sorted(f for name in ('Unemployment_Forecast', 'Unemployment_Forecast_Full') for f in (src / name).glob('*.py'))
    manifest = dict(status='complete', source_sha256=DIGEST, calibrated_band=ctx['band'].tolist(), points=POINTS,
                    sizes=list(SIZES), costs=list(COSTS), bootstrap=dict(reps=REPS, seed=SEED), numpy=np.__version__,
                    local_code={f.name: digest(f) for f in sorted(HERE.glob('*.py'))},
                    pilot_code={f.name: digest(f) for f in sorted(HERE.parent.glob('*.py'))},
                    shared_code={str(f.relative_to(src)): digest(f) for f in used},
                    outputs={f.name: digest(f) for f in sorted(out.iterdir())})
    (out / 'run.json').write_text(json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Fresh directory, never an existing run')
    run(parser.parse_args().out)
