"""Audit the unemployment sensitivity to all feasible signed stationary currents."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
from itertools import combinations, product
import json

import numpy as np

import current

MODELS = ("markov_100", "ph_100", "seasonal_100")
MONTHLY = ("AUS", "URY", "USA")
TV_RADIUS = .005
SMALL_PP = .02
EPS = 1e-12
CYCLE = np.array([[0., 1., -1.], [-1., 0., 1.], [1., -1., 0.]])


def tv_vertices(x, radius):
    """Vertices of the intersection of the E/U/I simplex and its TV ball."""
    if radius < 0 or not np.isfinite(radius) or not np.isfinite(x).all() or x.min() < 0:
        raise ValueError("Expected a probability vector and finite non-negative TV radius")
    current.near(x.sum(), 1.)
    lower, upper = np.maximum(0., x - radius), np.minimum(1., x + radius)
    vertices = []
    for i, j in combinations(range(3), 2):
        k = 3 - i - j
        for v_i, v_j in product((lower[i], upper[i]), (lower[j], upper[j])):
            v = np.empty(3)
            v[i], v[j], v[k] = v_i, v_j, 1. - v_i - v_j
            if lower[k] - EPS <= v[k] <= upper[k] + EPS:
                if not any(np.max(np.abs(v - u)) <= EPS for u in vertices):
                    vertices.append(np.maximum(v, 0.))
    return np.array(vertices)


class SignedOrbit:
    def __init__(self, p):
        if p.shape != (3, 3) or not np.isfinite(p).all() or p.min() <= 0:
            raise ValueError("Expected a strictly positive finite 3x3 transition matrix")
        current.near(p.sum(axis=1), 1.)
        self.pi = current.stationary(p)
        if self.pi.min() <= 0:
            raise ValueError("Expected positive stationary marginals")
        self.d = self.pi[:, None]
        w = self.d * p
        self.s = (w + w.T) / 2.
        self.a = float((w[0, 1] - w[1, 0]) / 2.)
        self.cap = float(min(self.s[0, 1], self.s[1, 2], self.s[2, 0]))
        self.ends = np.array([self.matrix(-self.cap), self.matrix(self.cap)])
        current.near(self.matrix(self.a), p)
        current.near(self.matrix(-self.a), w.T / self.d)
        current.near(self.ends.sum(axis=-1), np.ones((2, 3)))
        current.near(self.pi @ self.ends, np.array([self.pi, self.pi]))

    def matrix(self, a):
        if abs(a) > self.cap + EPS:
            raise ValueError("Circulation outside the feasible interval")
        return (self.s + a * CYCLE) / self.d

    def bounds(self, x, radius=0.):
        vertices = tv_vertices(x, radius) if radius else x[None, :]
        z = vertices @ self.ends
        participation = z[..., 0] + z[..., 1]
        if participation.min() <= 0:
            raise ValueError("Unemployment rate requires positive participation")
        rates = 100. * z[..., 1] / participation
        return float(rates.min()), float(rates.max())


def metrics(p, x, observed):
    orbit = SignedOrbit(p)
    lo, hi = orbit.bounds(x)
    joint_lo, joint_hi = orbit.bounds(x, TV_RADIUS)
    stationary_lo, stationary_hi = orbit.bounds(orbit.pi)
    full, reverse = current.rate(x @ p), current.rate(x @ orbit.matrix(-orbit.a))
    reversal_gap = abs(full - reverse)
    if (min(full, reverse) < lo - current.TOL or max(full, reverse) > hi + current.TOL
            or joint_lo > lo + current.TOL or joint_hi < hi - current.TOL):
        raise ValueError("Sensitivity envelope failed containment")
    current.near([stationary_lo, stationary_hi], [current.rate(orbit.pi)] * 2)
    return dict(
        low_pp=lo, high_pp=hi, width_pp=hi - lo, reversal_gap_pp=reversal_gap,
        stationary_width_pp=stationary_hi - stationary_lo,
        joint_low_pp=joint_lo, joint_high_pp=joint_hi, joint_width_pp=joint_hi - joint_lo,
        outside=not lo - current.TOL <= observed <= hi + current.TOL,
        joint_outside=not joint_lo - current.TOL <= observed <= joint_hi + current.TOL,
        small=hi - lo <= SMALL_PP, joint_small=joint_hi - joint_lo <= SMALL_PP,
    )


def audit(freq):
    splits = current.windows.load(freq)
    forecasts, seeds, hashes = current.forecasts(freq, splits)
    test = splits["test"]
    common = {c for c, n in Counter(c for c, _ in test["keys"]).items() if n == 12}
    if freq == "Q" and len(common) != 20:
        raise ValueError("Frozen Q_common must have 20 countries")
    selected = common if freq == "Q" else set(MONTHLY)
    if freq == "M" and {c for c, _ in test["keys"]} != selected:
        raise ValueError("Frozen monthly country universe changed")
    rows = []
    for n, (country, period) in enumerate(test["keys"]):
        if country not in selected:
            continue
        x, actual, truth = (test[k][n] for k in ("prev", "current", "y"))
        observed = float(current.rate(actual))
        for model in MODELS:
            samples = []
            expected = (0,) if model == "seasonal_100" else seeds
            for seed in expected:
                p = current.checked_matrix(forecasts[country, period, model, seed], x, actual, truth)
                if p.min() > 0:
                    samples.append(metrics(p, x, observed))
            # A date enters the primary summaries only with its complete frozen seed set.
            date = dict(scope="Q_common" if freq == "Q" else "M_" + country,
                        country=country, period=period, model=model, observed_pp=observed,
                        eligible_seeds=len(samples), expected_seeds=len(expected))
            if len(samples) == len(expected):
                date.update({k: float(np.mean([s[k] for s in samples])) for k in samples[0]})
                for key in ("outside", "joint_outside", "small", "joint_small"):
                    date[key + "_all"] = all(s[key] for s in samples)
                date.update(
                    small_all_and_outside_all=date["small_all"] and date["outside_all"],
                    joint_small_all_and_outside_all=date["joint_small_all"] and date["joint_outside_all"],
                    stationary_width_max_pp=max(s["stationary_width_pp"] for s in samples),
                )
            rows.append(date)
    return rows, dict(seeds=seeds, source_sha256={
        **hashes, "predictions.csv.gz": current.PREDICTION_SHA[freq], "run.json": current.RUN_SHA[freq],
    })


def summarize(rows):
    eligible = [r for r in rows if r["eligible_seeds"] == r["expected_seeds"]]
    counts = dict(expected_dates=len(rows), eligible_dates=len(eligible))
    groups = defaultdict(list)
    for row in eligible:
        groups[row["country"]].append(row)
    counts["eligible_countries"] = len(groups)
    for key in ("width_pp", "reversal_gap_pp", "joint_width_pp", "outside", "joint_outside"):
        values = [r[key] for r in eligible]
        counts["country_weighted_mean_" + key] = (
            float(np.mean([np.mean([r[key] for r in group]) for group in groups.values()]))
            if groups else None)
        if key.endswith("_pp"):
            counts["date_median_" + key] = float(np.median(values)) if values else None
    for key in ("outside_all", "joint_outside_all", "small_all", "joint_small_all",
                "small_all_and_outside_all", "joint_small_all_and_outside_all"):
        counts[key + "_dates"] = sum(row[key] for row in eligible)
    counts["stationary_width_max_pp"] = max(
        (r["stationary_width_max_pp"] for r in eligible), default=None)
    return counts


def csv_bytes(rows):
    out = io.StringIO(newline="")
    columns = list(dict.fromkeys(k for r in rows for k in r))
    writer = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: format(v, ".12g") if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue().encode("utf-8")


def artifacts():
    q, q_info = audit("Q")
    m, m_info = audit("M")
    scopes, groups = defaultdict(list), defaultdict(list)
    for row in q + m:
        scopes[row["scope"], row["model"]].append(row)
        groups[row["scope"], row["model"], row["country"]].append(row)
    summary = dict(threshold_pp=SMALL_PP, tv_radius=TV_RADIUS, source={"Q": q_info, "M": m_info},
                   scopes={})
    for (scope, model), rows in sorted(scopes.items()):
        summary["scopes"].setdefault(scope, {})[model] = summarize(rows)
    countries = [dict(scope=s, model=m, country=c, **summarize(rows))
                 for (s, m, c), rows in sorted(groups.items())]
    return {"summary.json": (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode("utf-8"),
            "country.csv": csv_bytes(countries),
            "dates.csv.gz": gzip.compress(csv_bytes(q + m), mtime=0)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare saved artifacts without writing")
    args = parser.parse_args()
    output = current.HERE / "OrbitResults"
    data = artifacts()
    if not args.check:
        output.mkdir(exist_ok=False)
    for name, body in data.items():
        path = output / name
        if args.check:
            if path.read_bytes() != body:
                raise ValueError(f"Replay differs: {path}")
        else:
            path.write_bytes(body)
    print("Checked" if args.check else "Wrote", ", ".join(data), "in", output)


if __name__ == "__main__":
    main()
