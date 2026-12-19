"""Synthetic six-month interval diagnostic with an unchanged point forecast."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "neural-poc"))
import neural

ORIGINS = neural.T
HORIZON = 6
AGE = np.array([0, 9, 12])
SPLITS = ((851101, 240), (851107, 100), (851109, 200))
ARMS = ("plain", "matched", "observable", "oracle")


def simulate(seed, regions, shock=False):
    """Return coarsened stocks, independent auxiliary samples and latent outcomes."""
    if regions % 2:
        raise ValueError("regions must be paired")
    bank, followup, inflow, outcome, masking = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(5))
    families = regions // 2
    size = np.repeat(bank.uniform(700, 1200, families), 2)
    phase = np.repeat(bank.uniform(0, 2 * np.pi, families), 2)
    twin = np.tile([-1, 1], families)
    persistence = np.repeat(bank.uniform(.848, .922, families), 2) + twin * .008
    share = np.repeat(bank.uniform(.04, .22, families), 2) + twin * .016
    intake = size * np.repeat(bank.uniform(.07, .16, families), 2)
    delta = .22 * np.arange(65) + phase[:, None]
    q = persistence[:, None] + .012 * np.sin(delta)
    rate = (intake[:, None] * (1 + .13 * np.cos(delta)))[..., None]
    entry = rate * np.column_stack((1 - share, .65 * share, .35 * share))[:, None]
    if shock:
        q[:, 48:] = np.minimum(.985, q[:, 48:] + .07)
        entry[:, 48:, 1:] *= 1.35
    # Time-major draws and separate streams preserve identical pre-shock data.
    matched = followup.binomial(120, q.T).T
    sampled_entries = inflow.poisson(.30 * entry.swapaxes(0, 1)).swapaxes(0, 1)
    state = np.round(size[:, None] * np.exp(-np.arange(13) / 5.5) / np.exp(-np.arange(13) / 5.5).sum()).astype(int)
    features, bands, truth = [], [], []
    for month in range(66):
        total = state.sum(axis=1)
        miss = .038 + .030 * (np.arange(13) == 12) + .023 * np.sin(.4 * month + phase[:, None])
        unknown = masking.binomial(state, miss)
        observed = state - unknown
        long = observed[:, -1]
        near = observed[:, 6:12].sum(axis=1)
        hidden = unknown.sum(axis=1)
        features.append(np.column_stack((total / (12 * size), total, near / total, long / total, hidden / total)))
        truth.append(state[:, -1])
        bands.append(np.column_stack((long, long + hidden)))
        if month < 65:
            realized_q = np.clip(q[:, month] + outcome.uniform(-.012, .012, regions), 0, 1)
            survive = outcome.binomial(state, realized_q[:, None])
            entrants = outcome.poisson(entry[:, month])
            state = np.column_stack((np.zeros(regions, int), survive[:, :-1]))
            state[:, -1] += survive[:, -1]
            state[:, AGE] += entrants
    return dict(features=np.stack(features, axis=1), bands=np.stack(bands, axis=1),
                truth=np.stack(truth, axis=1), q=q, entry=entry, matched=matched, sampled_entries=sampled_entries)


def inputs(data):
    """Prediction inputs only: no released future labels or realized outcomes."""
    f = data["features"]
    x = np.concatenate([f[:, ORIGINS + lag] for lag in (-2, -1, 0)], axis=2)
    norm = 100. / f[:, ORIGINS, 1]
    stock = 100 * np.stack((f[:, ORIGINS, 2] + f[:, ORIGINS, 3], f[:, ORIGINS, 4]), axis=-1)
    past = ORIGINS[:, None] + np.arange(-HORIZON, 0)
    q = data["matched"][:, past].mean(axis=2) / 120
    q_err = 1.65 * np.sqrt(q * (1 - q) / (HORIZON * 120)) + .015
    counts = data["sampled_entries"][:, past].sum(axis=2)
    exposure = .30 * HORIZON
    rate = counts / exposure
    e_err = 1.65 * np.sqrt(counts + 1) / exposure + .15 * rate

    def projected(q_bound, e_bound):
        return (np.repeat(q_bound[..., None], HORIZON, axis=-1),
                np.repeat((e_bound * norm[..., None])[..., None, :], HORIZON, axis=-2))

    obs = (*projected(np.maximum(q - q_err, 0), np.maximum(rate - e_err, 0)),
           *projected(np.minimum(q + q_err, 1), rate + e_err), q, rate * norm[..., None])
    future = ORIGINS[:, None] + np.arange(HORIZON)
    ideal = (data["q"][:, future], data["entry"][:, future] * norm[..., None, None])
    return x, stock, obs, ideal, norm


def reach(stock, low, high):
    """Backward Hamiltonian: p(a) is the marginal terminal reward of a unit at age a."""
    endpoints = []
    for index, (q, entry) in enumerate((low, high)):
        p = np.zeros((*stock.shape[:-1], 13))
        p[..., -1] = 1
        value = np.zeros(stock.shape[:-1])
        for step in reversed(range(HORIZON)):
            value += (p[..., AGE] * entry[..., step, :]).sum(axis=-1)
            p = p[..., np.r_[1:13, 12]] * q[..., step, None]
        endpoints.append(value + p[..., 6] * (stock[..., 0] + index * stock[..., 1]))
    return np.stack(endpoints, axis=-1)


def forward(stock, low, high):
    """Independent non-H check: propagate cohorts forward to the terminal age."""
    ends = []
    for i, (q, entry) in enumerate((low, high)):
        cohort = np.zeros((*stock.shape[:-1], 13))
        cohort[..., 6] = stock[..., 0] + i * stock[..., 1]
        for k in range(HORIZON):
            cohort *= q[..., k, None]
            terminal = cohort[..., -1] + cohort[..., -2]
            cohort = np.roll(cohort, 1, axis=-1)
            cohort[..., 0] = 0
            cohort[..., -1] = terminal
            cohort[..., AGE] += entry[..., k, :]
        ends.append(cohort[..., -1])
    return np.stack(ends, axis=-1)


def offset(raw, label):
    residual = np.maximum(raw[:, 0] - label[:, 0], label[:, 1] - raw[:, 2])
    rank = math.ceil(.90 * (len(residual) + 1))
    if rank > len(residual):
        raise ValueError("calibration requires at least nine independent units")
    return float(np.sort(residual)[rank - 1])


def calibrate(raw, amount):
    lo, mid, hi = np.moveaxis(raw, -1, 0)
    return np.stack((np.maximum(0, np.minimum(mid, lo - amount)), mid, np.maximum(mid, hi + amount)), axis=-1)


def feature_sets(x, obs):
    qlo, elo, qhi, ehi, q, e = obs
    extra = [qlo[..., :1], qhi[..., :1], elo[..., 0, :], ehi[..., 0, :], q[..., None], e]
    return x, np.concatenate([x, *extra], axis=-1)


def fit_ridge(x, center, label):
    mean, scale = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-8)
    z = (x - mean) / scale
    target = np.maximum(0, np.stack((center - label[:, 0], label[:, 1] - center), axis=-1))
    slope = np.linalg.solve(z.T @ z + .03 * len(z) * np.eye(z.shape[-1]), z.T @ target)
    return mean, scale, target.mean(axis=0), slope


def predict(model, heads, data):
    x, stock, obs, ideal, _ = data
    center = model.predict(neural.flat(x))[:, 1].reshape(x.shape[:-1])
    raw = {}
    for arm, features, (mean, scale, intercept, slope) in zip(ARMS, feature_sets(x, obs), heads):
        left, right = np.moveaxis(np.maximum(0, (features - mean) / scale @ slope + intercept), -1, 0)
        raw[arm] = calibrate(np.stack((center - left, center, center + right), axis=-1), 0.)
    errors = {}
    for arm, low, high in (("observable", obs[:2], obs[2:4]), ("oracle", ideal, ideal)):
        l, u = np.moveaxis(reach(stock, low, high), -1, 0)
        errors[arm] = float(np.max(np.abs(np.stack((l, u), axis=-1) - forward(stock, low, high))))
        if errors[arm] > 1e-10:
            raise AssertionError("backward and forward endpoint calculations disagree")
        raw[arm] = calibrate(np.stack((l, center, u), axis=-1), 0.)
    return raw, errors


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(arrays):
    return hashlib.sha256(b"".join(np.asarray(value).tobytes() for value in arrays)).hexdigest()


def evaluate(predictions, truths):
    metrics, comparisons, rows = {}, {}, []
    slices = {"stable": np.ones(len(ORIGINS), bool), "onset": ORIGINS == 48, "sustained": ORIGINS >= 48}
    test_families = len(truths["stable"]) // 2
    draw = np.random.default_rng(851127).integers(0, test_families, (2000, test_families))
    names = ("coverage", "width", "interval_score", "median_mae")
    for scenario, keep in slices.items():
        y = truths["stable" if scenario == "stable" else "stress"][:, keep]
        for style in ("raw", "cal"):
            for arm in ARMS:
                per_seed = []
                for seed in neural.SEEDS:
                    prefix = f"{'stable' if scenario == 'stable' else 'stress'}-{seed}-{style}"
                    lo, mid, hi = np.moveaxis(predictions[f"{prefix}-{arm}"][:, keep], -1, 0)
                    np.testing.assert_array_equal(mid, predictions[f"{prefix}-plain"][:, keep, 1])
                    width = hi - lo
                    loss = width + 20 * np.maximum.reduce((lo - y, y - hi, np.zeros_like(y)))
                    per_seed.append(np.stack(((lo <= y) & (y <= hi), width, loss, abs(mid - y)), axis=-1))
                metric = np.mean(per_seed, axis=0).reshape(test_families, 2, -1, 4).mean(axis=(1, 2))
                metrics[scenario, style, arm] = metric
                rows.append(dict(scenario=scenario, style=style, arm=arm, **dict(zip(names, metric.mean(axis=0)))))
        for arm in ("observable", "oracle"):
            for ref in ("plain", "matched"):
                dm = metrics[scenario, "cal", arm] - metrics[scenario, "cal", ref]
                ci = np.percentile(dm[draw].mean(axis=1), [2.5, 97.5], axis=0)
                comparisons[f"{scenario}-{arm}-{ref}"] = {
                    key: [float(avg), float(lo), float(hi)]
                    for key, avg, lo, hi in zip(names, dm.mean(axis=0), *ci)
                }

    def coverage_ok(scenario, arm, ref):
        return bool(metrics[scenario, "cal", arm][:, 0].mean() >= .85 and
                    comparisons[f"{scenario}-{arm}-{ref}"]["coverage"][0] >= -.03)

    stable = {arm: all(coverage_ok("stable", arm, ref) and
                       all(comparisons[f"stable-{arm}-{ref}"][m][2] < 0 for m in names[1:3])
                       for ref in ("plain", "matched")) for arm in ("observable", "oracle")}
    stress = {arm: all(coverage_ok(scenario, arm, "matched") for scenario in ("onset", "sustained"))
              for arm in stable}
    return rows, dict(stable_gate=stable, stress_gate=stress, comparisons=comparisons)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    train, cal = (simulate(*split) for split in SPLITS[:2])
    train_data, cal_data = inputs(train), inputs(cal)
    x, _, obs, _, norm = train_data
    tx, sx = [neural.flat(f[:, -24:]) for f in feature_sets(x, obs)]
    label = neural.flat((train["bands"][:, ORIGINS + HORIZON] * norm[..., None])[:, -24:])
    rng = np.random.default_rng(851123)
    ix = np.arange(0, SPLITS[1][1], 2) + rng.integers(0, 2, SPLITS[1][1] // 2)
    ts = rng.integers(0, len(ORIGINS), len(ix))
    cal_label = (cal["bands"][:, ORIGINS + HORIZON] * cal_data[-1][..., None])[ix, ts]
    fit, manifest, errors = {}, {}, {}
    for seed in neural.SEEDS:
        model = neural.Model(tx, label, np.zeros_like(label), seed).fit("none", 0.)
        center = model.predict(tx)[:, 1]
        heads = [fit_ridge(f, center, label) for f in (tx, sx)]
        raw, errors["calibration"] = predict(model, heads, cal_data)
        shifts = {arm: offset(raw[arm][ix, ts], cal_label) for arm in ARMS}
        manifest[seed] = dict(model=model.fingerprint(), heads=[fingerprint(h) for h in heads],
                              offsets=shifts, calibration_coverage={
                                  arm: float(((p[:, 0] <= cal_label[:, 0]) & (p[:, 2] >= cal_label[:, 1])).mean())
                                  for arm in ARMS for p in (calibrate(raw[arm][ix, ts], shifts[arm]),)})
        fit[seed] = model, heads, shifts
    write_json(out / "fit-lock.json", dict(settings=manifest, splits=SPLITS, calibration_indices=list(zip(ix.tolist(), ts.tolist())),
               source={p.name: sha(p) for p in (HERE / "DESIGN.md", Path(__file__), Path(neural.__file__))},
               numpy=np.__version__))
    normal, stress = (simulate(*SPLITS[2], shock=shock) for shock in (False, True))
    forecasts = {}
    norm_by_test = {}
    for test, regions in (("stable", normal), ("stress", stress)):
        data = inputs(regions)
        norm_by_test[test] = data[-1]
        for seed, (model, heads, shifts) in fit.items():
            raw, errors[f"{test}-{seed}"] = predict(model, heads, data)
            for arm, p in raw.items():
                forecasts[f"{test}-{seed}-raw-{arm}"] = p
                forecasts[f"{test}-{seed}-cal-{arm}"] = calibrate(p, shifts[arm])
    np.savez_compressed(out / "forecasts.npz", **forecasts)
    write_json(out / "prediction-lock.json", {p: sha(out / p) for p in ("fit-lock.json", "forecasts.npz")})
    truths = {name: regions["truth"][:, ORIGINS + HORIZON] * norm_by_test[name]
              for name, regions in (("stable", normal), ("stress", stress))}
    np.savez_compressed(out / "truth.npz", **truths)
    rows, result = evaluate(forecasts, truths)
    write_json(out / "verdict.json", dict(**result, forward_max_error=errors))
    with (out / "summary.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({k: v for k, v in result.items() if k.endswith("_gate")}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True, help="New directory for frozen forecasts and scores")
    run(cli.parse_args().output)
