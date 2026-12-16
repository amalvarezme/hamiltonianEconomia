"""One-step calendar windows and non-fitted controls for the E/U/I flow pilot."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np


_SOURCE = Path(__file__).resolve().parents[1] / "international-labour-flows"
_RELEASE_SHA256 = "4ec25ccb9db2024eaa7d3242d1b44d980fd2699ed186f3e5d06cba99a6b46040"
_STATES = "EUI"  # Published order: origins on rows, destinations on columns.
_CELLS = tuple(i + j for i in _STATES for j in _STATES)
_PROVIDERS = {
    "M": {"ABS_GM1", "BLS_CPS", "URY_INE_ECH"},
    "Q": {"Eurostat"},
}
_LENGTH = {"M": 12, "Q": 4}


def _audited_rows():
    data = (_SOURCE / "matrices.csv").read_bytes()
    audit = json.loads((_SOURCE / "audit.json").read_text(encoding="utf-8"))
    if hashlib.sha256(data).hexdigest() != _RELEASE_SHA256 or (
        audit["sha256"]["matrices.csv"] != _RELEASE_SHA256
    ):
        raise ValueError("matrices.csv SHA-256 does not match the frozen release and audit.json")
    return csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))


def load(freq):
    """Return chronological train/val/test data for monthly ('M') or quarterly ('Q') targets."""
    if freq not in _LENGTH:
        raise ValueError("Frequency must be 'M' or 'Q'")
    length = _LENGTH[freq]
    series = defaultdict(dict)
    for row in _audited_rows():
        if row["frequency"] != freq or row["provider"] not in _PROVIDERS[freq]:
            continue
        period = row["period"]
        year, unit = period.split("-")
        ordinal = int(year) * length + int(unit.removeprefix("Q")) - 1
        scope = tuple(row[key] for key in ("country", "provider", "adjustment", "unit", "age"))
        if ordinal in series[scope]:
            raise ValueError(f"Duplicate period in {scope}: {period}")
        counts = np.array([float(row[cell]) for cell in _CELLS]).reshape(3, 3)
        matrix = np.array([float(row[f"p_{cell}"]) for cell in _CELLS]).reshape(3, 3)
        series[scope][ordinal] = period, matrix, counts.sum(axis=0) / counts.sum()

    splits = {
        split: {key: [] for key in ("keys", "x", "y", "prev", "current")}
        for split in ("train", "val", "test")
    }
    for scope, points in sorted(series.items()):
        country = scope[0]
        for target in sorted(points):
            year = target // length
            history = range(target - length, target)
            if year >= 2026 or not all(date in points for date in history):
                continue
            split = "train" if year <= 2019 else "val" if year <= 2022 else "test"
            data = splits[split]
            period, matrix, margin = points[target]
            data["keys"].append((country, period))
            data["x"].append([points[date][1] for date in history])
            data["y"].append(matrix)
            data["prev"].append(points[target - 1][2])
            data["current"].append(margin)

    for data in splits.values():
        for key, shape in (("x", (length, 3, 3)), ("y", (3, 3)), ("prev", (3,)), ("current", (3,))):
            data[key] = np.array(data[key], dtype=np.float64).reshape(len(data["keys"]), *shape)
        counts = Counter(country for country, _ in data["keys"])
        data["weights"] = np.array([1.0 / (len(counts) * counts[c]) for c, _ in data["keys"]])
    return splits


def _reversibilize(p):
    """Average P with its stationary time reversal, for row-stochastic P."""
    transpose = p.swapaxes(-1, -2)
    system = transpose - np.eye(3)
    system[..., -1, :] = 1.0
    rhs = np.array([[0.0], [0.0], [1.0]])  # Replace one invariant equation by normalization.
    pi = np.linalg.solve(system, rhs)[..., 0]
    if (pi <= 0).any():
        raise ValueError("Stationary reversibilization requires positive stationary weights")
    reverse = transpose * pi[..., None, :] / pi[..., :, None]
    return (p + reverse) / 2.0


def controls(x):
    """Return persistence, same-season and trailing-mean controls from x alone."""
    result = {"mean": x.mean(axis=1)}
    for name, anchor in (("last", x[:, -1]), ("seasonal", x[:, 0])):
        reversible = _reversibilize(anchor)
        result[f"{name}_0"] = reversible
        result[f"{name}_50"] = (reversible + anchor) / 2.0
        result[f"{name}_100"] = anchor
    return result
