"""Replay the frozen two-cell study on linked 2026 quarters without tuning."""
import argparse
import csv
from collections import defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
import torch as t

from forecast import CFG, ROOT, batch, fit, old, panels, readout, reweight
# The old pilots prepend their own directories; several contain a run.py.
_run_spec = spec_from_file_location('two_cell_scoring', ROOT/'run.py')
_scoring = module_from_spec(_run_spec)
_run_spec.loader.exec_module(_scoring)


def load_tables():
    with old.bounds.FLOW_PATH.open() as stream:
        return {(row['country'], int(row['period'][:4])*4 + int(row['period'][-1])-1): table
                for row, table in old.bounds.eligible_quarter_counts(csv.DictReader(stream))}


def peers(reference):
    return sorted({c for c, _ in reference['keys']})


def ols_design(x):
    return t.cat([x.new_ones(len(x), 1), x[:, -1, [0, 2, 3, 4, 5, 6, 7]],
                  x[:, :1, 2] - x[:, -1:, 2]], 1)


def ols_coefficients(train):
    return t.linalg.lstsq(ols_design(train['x']), train['y'][:, 2]-train['b'][:, 2],
                         driver='gels').solution


def build_part(tables, cohort, years, beta):
    """Extend old.linked's closed-over dates; verify its historical slice before scoring."""
    keys, x, destinations, origins, lagged_tables = [], [], [], [], []
    quarters = [4*year+q for year in years for q in range(4)]
    for c, q in product(cohort, quarters):
        if not all((c, k) in tables for k in range(q-4, q+1)):
            continue
        keys.append((c, q))
        history = [tables[c, k] for k in range(q-4, q)]
        levels = [old.composition(table) for table in history]
        window = []
        for row, table in zip(levels, history, strict=True):
            r, dest = old.bounds.margins(table)
            shift = [(a-b)*100/sum(table) for a, b in zip(r[:2], dest[:2])]
            window.append(np.r_[(row-np.array([60, 55, 10]))/10, shift, np.eye(4)[q % 4]])
        x.append(window)
        destinations.append(old.composition(tables[c, q]))
        origins.append(levels[-1])
        lagged_tables.append(history[-1])
    features = t.tensor(np.array(x))
    base = t.tensor(origins, dtype=features.dtype)
    return dict(keys=keys, x=features, b=base, y=t.tensor(destinations, dtype=features.dtype),
                anchor=base[:, 2]+ols_design(features) @ beta, **batch(lagged_tables))


def check_panel(rebuilt, historical):
    if rebuilt['keys'] != historical['keys']:
        raise ValueError('Historical linked panel key drift')
    for field in ('x', 'anchor', 'y', 'm', 'f'):
        np.testing.assert_allclose(rebuilt[field], historical[field], rtol=0, atol=1e-12,
                                   err_msg=f'Historical linked panel {field} drift')


def check_replay(replay, frozen):
    names = ('encoder', 'arm', 'seed', 'epoch', 'country', 'target', 'pair')
    numeric = tuple(k for k in replay[0] if k not in names)
    for predicted, reference in zip(replay, frozen, strict=True):
        if any(str(predicted[k]) != reference[k] for k in names):
            raise ValueError(f'Frozen replay label drift at {reference}')
        np.testing.assert_allclose([predicted[k] for k in numeric],
            [float(reference[k]) for k in numeric], rtol=0, atol=1e-10)


def summarize(results):
    groups = defaultdict(list)
    for row in results['budget']:
        groups[row['encoder'], row['arm'], row['policy']].append(row)
    for row in results['scores']:
        for control in ('ols', 'full'):
            groups[row['encoder'], row['arm'], control].append(dict(
                mae=abs(row[control]-row['y']), diameter=None, width=None,
                fidelity=abs(row[control]-row['full'])))
    for (encoder, arm, policy), rows in sorted(groups.items()):
        yield dict(encoder=encoder, arm=arm, policy=policy,
                   **{k: mean(r[k] for r in rows) if rows[0][k] is not None else None
                      for k in ('mae', 'diameter', 'width', 'fidelity')})


def run(out):
    t.set_default_dtype(t.float64)
    t.set_num_threads(1)
    t.use_deterministic_algorithms(True)
    train, val, historical = panels()
    data, cohort, beta = load_tables(), peers(historical), ols_coefficients(train)
    check_panel(build_part(data, cohort, range(2023, 2026), beta), historical)
    stress = build_part(data, cohort, [2026], beta)
    results = dict(scores=[], budget=[])
    replay = dict(scores=[], budget=[])

    def evaluate(encoder, arm, seed, epoch, estimate):
        wval = estimate(val)[1]
        for part, output in [(historical, replay), (stress, results)]:
            base, w = estimate(part)
            _scoring.score(part, val, w, wval, base, encoder, arm, seed, epoch, output)

    evaluate('accounting', 'slope', 0, 0, lambda p: (p['b'][:, 2].numpy(), reweight(p['m'])))
    for encoder, arm, seed in product(CFG['families'], CFG['arms'], CFG['seeds']):
        net, epoch = fit(train, val, encoder, arm, seed)

        def estimate(p):
            with t.no_grad():
                base, w = readout(net, p)
            return base.numpy(), w.numpy()

        evaluate(encoder, arm, seed, epoch, estimate)
        if seed == CFG['seeds'][-1]:
            print(encoder, arm, flush=True)
    with (ROOT/'Results'/'scores.csv').open() as stream:
        check_replay(replay['scores'], csv.DictReader(stream))

    out.mkdir()
    old.write(out/'scores.csv', results['scores'])
    old.write(out/'summary.csv', list(summarize(results)))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path, help='new output directory')
    destination = cli.parse_args().output
    if destination.exists():
        cli.error('output already exists')
    run(destination)
