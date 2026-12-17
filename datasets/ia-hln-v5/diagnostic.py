"""Post hoc mask-only comparator and correctness-adjusted policy counts."""
from collections import Counter, defaultdict
import numpy as np
from Unemployment_Forecast import bottleneck

from disclosure import _candidates, _update
from states import bounds, decided, signed, truth_labels


def _templates(shown):
    # Cell indices are 0..8, so the concatenation unambiguously encodes the mask.
    return [''.join(map(str, np.flatnonzero(np.isnan(row)))) for row in shown]


def learn(shown, box, actual):
    """Maximize correct resolutions per mask in training only; ties by row-major order."""
    templates = _templates(shown)
    rows, cols = _candidates(shown, bounds(shown, box).label)
    observed = actual.reshape(-1, 9)[rows, cols]
    labels = _update(shown, box, rows, cols, observed).label
    good = decided(labels) & (labels == truth_labels(bottleneck.current(actual))[rows])
    hits = defaultdict(Counter)
    for i, j, success in zip(rows, cols, good, strict=True):
        hits[templates[i]][int(j)] += int(success)
    return {key: min(counts, key=lambda cell: (-counts[cell], cell)) for key, counts in hits.items()}


def compare(shown, box, actual, trial, truth, preferences):
    """Count correct resolutions, not just nonempty claims, on the fixed eligible panel."""
    templates = _templates(shown)
    before = trial.before.label
    rows, cols = _candidates(shown, before)
    historical = np.array([preferences.get(key, int(key[0]) if key else -1) for key in templates])
    policies = {'policy': trial.choice[rows] == cols, 'training': historical[rows] == cols}
    if any(not np.array_equal(rows[take], np.flatnonzero(trial.choice >= 0)) for take in policies.values()):
        raise AssertionError("A policy did not request exactly one available cell")
    labels = _update(shown, box, rows, cols, actual.reshape(-1, 9)[rows, cols]).label
    reference = truth_labels(truth)
    count = np.bincount(rows, minlength=len(before))
    fixed = trial.before.valid & (trial.choice < 0)
    report = {name: {} for name in [*policies, 'uniform', 'oracle']}
    for name, measure in {
        'correct': lambda x, y: decided(x) & (x == y),
        'correct_signed': lambda x, y: signed(x) & (x == y),
        'resolved': lambda x, y: decided(x),
        'signed': lambda x, y: signed(x),
        'incompatible': lambda x, y: x == 'invalid',
    }.items():
        start = int(measure(before, reference)[fixed].sum())
        candidate = measure(labels, reference[rows])
        for method, take in policies.items():
            report[method][name] = start + int(candidate[take].sum())
        report['uniform'][name] = start + float((candidate / count[rows]).sum())
        # Hindsight optimizes each metric separately, minimizing failures.
        totals = np.bincount(rows, weights=candidate, minlength=len(before))
        possible = (totals == count) & (count > 0) if name == 'incompatible' else totals > 0
        report['oracle'][name] = start + int(possible.sum())
    return report
