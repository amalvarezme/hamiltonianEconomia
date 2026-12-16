"""Replay frozen circulation ablations; no model fitting or threshold selection."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "circulation-transformer-pilot"
sys.path.insert(0, str(PILOT))
import windows

GATE_PP = .01
TOL = 1e-8
KINDS = ("markov", "ctmc", "ph")
PREDICTION_SHA = {
    "Q": "950ebb4d20ffe528b22256e2bcd80c039f49ee666363fbdf1d1e4ce911030194",
    "M": "d8247ef8595cabb7c5eb1b5268088a4ec0e3bf85315936f3a6ef17a645358760",
}
RUN_SHA = {
    "Q": "1064e62b53d3ff14570db6d1cd1584390810f6141be92104464f4b660a940c7c",
    "M": "1b3c2aaf55ddfdc82f98e7d5d7721b02abedf98a38ba715bd9d2fbad5f143c97",
}
PILOT_FILES = {"config.json", "runner.py", "transformer.py", "dynamics.py",
               "windows.py", "../international-labour-flows/matrices.csv"}


def rate(z):
    return 100 * z[1] / (z[0] + z[1])


def near(a, b):
    np.testing.assert_allclose(a, b, atol=TOL, rtol=0, equal_nan=False)


def stationary(p):
    system = p.T - np.eye(3)
    system[-1] = 1.
    return np.linalg.solve(system, np.array([0., 0., 1.]))


def paired_effect(x, full, zero, actual, pi=None):
    """Exact finite-change decomposition in E/U/I order and paired rate loss."""
    pi = stationary(full) if pi is None else pi
    near(pi @ full, pi)
    near(pi @ zero, pi)
    delta = full - zero
    near(x @ delta, (x - pi) @ delta)
    z, ref = x @ full, x @ zero
    move = rate(z) - rate(ref)
    denom = z[:2].sum() * ref[:2].sum()
    d_e, d_u = (x @ delta)[:2]
    u_term, e_term = 100 * ref[0] * d_u / denom, -100 * ref[1] * d_e / denom
    near(move, u_term + e_term)
    loss, loss0 = abs(rate(actual) - rate(z)), abs(rate(actual) - rate(ref))
    gain = loss0 - loss
    if abs(gain) > abs(move) + TOL:
        raise ValueError("Rate movement does not bound the paired absolute-loss change")
    return dict(shift_pp=move, u_term_pp=u_term, e_term_pp=e_term,
                gain_zero_pp=gain, full_mae_pp=loss, zero_mae_pp=loss0,
                distance_tv=np.abs(x - pi).sum() / 2)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locked(path, expected):
    got = sha(path)
    if got != expected:
        raise ValueError(f"Frozen SHA-256 mismatch for {path}: {got}")


def forecasts(freq, splits):
    directory = PILOT / "Results" / freq
    metadata, predictions = directory / "run.json", directory / "predictions.csv.gz"
    locked(metadata, RUN_SHA[freq])
    locked(predictions, PREDICTION_SHA[freq])
    run = json.loads(metadata.read_text(encoding="utf-8"))
    if (run["frequency"] != freq or set(run["hashes"]) != PILOT_FILES
            or run["split_sizes"] != {k: len(v["keys"]) for k, v in splits.items()}):
        raise ValueError("Pilot metadata does not match the loaded split")
    for path, digest in run["hashes"].items():
        locked(PILOT / path, digest)
    config = json.loads((PILOT / "config.json").read_text(encoding="utf-8"))
    seeds = config["seeds"]
    methods = [f"{kind}_{suffix}" for kind, suffix in product(KINDS, ("100", "frozen_0"))]
    used = {}
    with gzip.open(predictions, "rt", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            method = row["method"]
            if method not in methods and method != "seasonal_100":
                continue
            key = (row["country"], row["period"], method, int(row["seed"]))
            if key in used:
                raise ValueError(f"Duplicate frozen forecast: {key}")
            used[key] = row
    expected = {(*key, method, seed) for key, method, seed in product(
        splits["test"]["keys"], methods, seeds)}
    expected.update((*key, "seasonal_100", 0) for key in splits["test"]["keys"])
    if set(used) != expected:
        raise ValueError("Frozen forecasts do not match every target, model and seed")
    return used, seeds, run["hashes"]


def oracle_origins(freq, keys):
    """The outcome table's normalized row sums are only available ex post."""
    keys = set(keys)
    result = {}
    for row in windows._audited_rows():
        key = (row["country"], row["period"])
        if row["frequency"] == freq and row["provider"] in windows._PROVIDERS[freq] and key in keys:
            if key in result:
                raise ValueError(f"Ambiguous origin cohort: {key}")
            counts = np.array([float(row[cell]) for cell in windows._CELLS]).reshape(3, 3)
            result[key] = counts.sum(axis=1) / counts.sum()
    if result.keys() != keys:
        raise ValueError("Origin cohort unavailable for a frozen test target")
    return result


def matrix_loss(p, truth):
    return 100 * np.abs(p - truth).mean()


def circulation(p, pi):
    traffic = pi[:, None] * p
    forward, backward = traffic[[0, 1, 2], [1, 2, 0]], traffic[[1, 2, 0], [0, 1, 2]]
    return np.max(np.abs(forward - backward) / (forward + backward))


def checked_matrix(row, x, actual, truth):
    p = np.array([float(row[cell]) for cell in windows._CELLS]).reshape(3, 3)
    if not np.isfinite(p).all() or p.min() < 0:
        raise ValueError("Invalid frozen transition matrix")
    near(p.sum(axis=1), 1.)
    pred, obs = rate(x @ p), rate(actual)
    near([pred, obs, rate(x), abs(obs - pred), matrix_loss(p, truth)],
         [float(row[k]) for k in ("u_hat", "u_actual", "u_prev", "u_mae_pp", "matrix_mae_pp")])
    return p


def seed_metrics(x, oracle, actual, truth, full, zero, seasonal, kappa):
    pi = stationary(full)
    near(circulation(full, pi), kappa)
    near(circulation(zero, pi), 0.)
    effect = paired_effect(x, full, zero, actual, pi)
    oracle_effect = paired_effect(oracle, full, zero, actual, pi)
    seasonal_mae = abs(rate(x @ seasonal) - rate(actual))
    exposure = abs(effect["shift_pp"])
    return dict(
        exposure_pp=exposure, **effect,
        abs_u_term_pp=abs(effect["u_term_pp"]), abs_e_term_pp=abs(effect["e_term_pp"]),
        cancellation_pp=abs(effect["u_term_pp"]) + abs(effect["e_term_pp"]) - exposure,
        actual_move_pp=abs(rate(actual) - rate(x)),
        full_zero_matrix_gap_pp=matrix_loss(full, zero),
        full_matrix_mae_pp=matrix_loss(full, truth),
        zero_matrix_mae_pp=matrix_loss(zero, truth),
        seasonal_matrix_mae_pp=matrix_loss(seasonal, truth),
        seasonal_mae_pp=seasonal_mae, gain_seasonal_pp=seasonal_mae - effect["full_mae_pp"],
        kappa=kappa,
        origin_mismatch_tv=np.abs(x - oracle).sum() / 2,
        mismatch_alone_abs_pp=abs(rate(actual) - rate(x @ truth)),
        oracle_exposure_pp=abs(oracle_effect["shift_pp"]),
        oracle_full_mae_pp=oracle_effect["full_mae_pp"],
        oracle_zero_mae_pp=oracle_effect["zero_mae_pp"],
        oracle_gain_zero_pp=oracle_effect["gain_zero_pp"],
        oracle_seasonal_mae_pp=abs(rate(oracle @ seasonal) - rate(actual)),
    )


def audit(freq):
    splits = windows.load(freq)
    test = splits["test"]
    frozen, seeds, hashes = forecasts(freq, splits)
    origins = oracle_origins(freq, test["keys"])
    counts = Counter(country for country, _ in test["keys"])
    rows, max_residual = [], 0.
    for n, (country, period) in enumerate(test["keys"]):
        key = country, period
        x, actual, truth = (test[k][n] for k in ("prev", "current", "y"))
        oracle = origins[key]
        near(oracle @ truth, actual)
        max_residual = max(max_residual, float(np.max(abs(oracle @ truth - actual))))
        seasonal = checked_matrix(frozen[(*key, "seasonal_100", 0)], x, actual, truth)
        near(seasonal, test["x"][n, 0])
        for kind in KINDS:
            paired = []
            for seed in seeds:
                full_row = frozen[(*key, f"{kind}_100", seed)]
                zero_row = frozen[(*key, f"{kind}_frozen_0", seed)]
                full, zero = (checked_matrix(row, x, actual, truth) for row in (full_row, zero_row))
                near(float(zero_row["kappa"]), 0.)
                paired.append(seed_metrics(x, oracle, actual, truth, full, zero, seasonal,
                                           float(full_row["kappa"])))
            date = {k: float(np.mean([p[k] for p in paired])) for k in paired[0]}
            date["gated_mae_pp"] = date["full_mae_pp" if date["exposure_pp"] >= GATE_PP
                                        else "zero_mae_pp"]
            rows.append(dict(country=country, period=period, model=kind,
                             q_common=freq == "Q" and counts[country] == 12, **date))
    return rows, dict(windows=len(test["keys"]), seeds=seeds, inputs={
        **hashes, "predictions.csv.gz": PREDICTION_SHA[freq], "run.json": RUN_SHA[freq]},
        max_oracle_target_residual=max_residual)


def summarize(rows, subset):
    eligible, selected = Counter(), defaultdict(list)
    for row in rows:
        country = row["country"]
        eligible[country] += 1
        high = row["exposure_pp"] >= GATE_PP
        if subset == "all" or high == (subset == "high"):
            selected[country].append(row)
    coverage = sum(len(selected.get(c, [])) / n for c, n in eligible.items()) / len(eligible)
    columns = [k for k in rows[0] if k not in ("country", "period", "model", "q_common")]
    by_country = [{k: float(np.mean([r[k] for r in dates])) for k in columns}
                  for dates in selected.values()]
    means = {k: round(float(np.mean([r[k] for r in by_country])), 8) if by_country else None
             for k in columns}
    return dict(dates=sum(map(len, selected.values())), countries=len(by_country), coverage=coverage,
                wins_vs_zero=sum(r["full_mae_pp"] + TOL < r["zero_mae_pp"] for r in by_country),
                wins_vs_seasonal=sum(r["full_mae_pp"] + TOL < r["seasonal_mae_pp"]
                                     for r in by_country), **means)


def screen_correlations(rows):
    """Descriptive country-centered Pearson checks; no fitted gate or ranking rule."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["country"]].append(row)
    keys = ("exposure_pp", "distance_tv", "kappa", "gain_zero_pp")
    blocks = [np.array([[row[k] for k in keys] for row in dates]) for dates in groups.values()]
    centered = np.concatenate([(b - b.mean(axis=0)) / np.sqrt(len(b)) for b in blocks])
    correlations = np.corrcoef(centered, rowvar=False)
    return {key: {"exposure": round(float(correlations[i, 0]), 6),
                  "gain": round(float(correlations[i, -1]), 6)}
            for i, key in enumerate(keys[:-1])}


def artifacts():
    q, q_info = audit("Q")
    m, m_info = audit("M")
    summaries = dict(gate_pp=GATE_PP, provenance={"Q": q_info, "M": m_info}, scopes={})
    countries = []
    for scope, rows in (("Q_common", [r for r in q if r["q_common"]]),
                        ("Q_available", q), ("M_available", m)):
        summaries["scopes"][scope] = {}
        for kind in KINDS:
            subset = [r for r in rows if r["model"] == kind]
            groups = sorted({r["country"] for r in subset})
            summaries["scopes"][scope][kind] = {
                **{g: summarize(subset, g) for g in ("all", "high", "low")},
                "screen_correlations": screen_correlations(subset),
            }
            for country in groups:
                country_rows = [r for r in subset if r["country"] == country]
                if scope == "Q_available" and country_rows[0]["q_common"]:
                    # Q_available retains the additional countries only in the country table.
                    continue
                label = "Q_additional" if scope == "Q_available" else scope
                countries.append(dict(scope=label, model=kind, country=country,
                                      **summarize(country_rows, "all")))
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(countries[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(countries)
    return {"summary.json": json.dumps(summaries, indent=2, allow_nan=False) + "\n",
            "country.csv": out.getvalue()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare existing artifacts without writing")
    args = parser.parse_args()
    output = HERE / "CurrentResults"
    data = artifacts()
    if not args.check:
        output.mkdir(exist_ok=False)
    for file, body in data.items():
        target = output / file
        if args.check:
            if target.read_bytes() != body.encode("utf-8"):
                raise ValueError(f"Replay differs: {target}")
        else:
            target.write_bytes(body.encode("utf-8"))
    print("Checked" if args.check else "Wrote", ", ".join(data), "in", output)


if __name__ == "__main__":
    main()
