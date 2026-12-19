"""Cross learned transition estimates with statistical and Hamiltonian bands."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "transition-gate"))
import gate

ORIGINS = gate.ORIGINS
AGE = gate.AGE
H = gate.HORIZON
LEARNERS = ("fixed", "pooled", "latent")
ARMS = tuple(f"{m}-{view}" for m in LEARNERS for view in ("stat", "joint")) + ("fixed-box",)
SPLITS = ((861101, 240), (861103, 120), (861107, 100), (861109, 200))


def simulate(seed, n, shock=False):
    """Use prior seasonal drivers; generate fresh age-specific stocks and observations."""
    driver = gate.simulate(seed, n, False)
    init, follow, arrivals, outcome, masking = map(np.random.default_rng, np.random.SeedSequence([seed, 89]).spawn(5))
    q0, entry = driver["q"], driver["entry"].copy()
    contrast = np.repeat(init.uniform(.012, .050, n // 2), 2)
    d = contrast[:, None] + .006 * np.sin(np.arange(65)[None, :] * .22)
    q = np.stack((q0 - .45 * d, q0 + .55 * d), axis=-1)
    if shock:
        q[:, 48:] = np.minimum(.985, q[:, 48:] + .07)
        entry[:, 48:, 1:] *= 1.35
    # Draw time-major in independent streams so no information propagates backward.
    matched = follow.binomial(120, q.swapaxes(0, 1)).swapaxes(0, 1)
    aux = arrivals.poisson(.30 * entry.swapaxes(0, 1)).swapaxes(0, 1)
    f0 = driver["features"][:, 0, 1]
    pop = f0 / driver["features"][:, 0, 0]
    age = np.arange(13)
    proportions = np.exp(-age / 5.5)
    stock = np.rint(f0[:, None] * proportions / proportions.sum()).astype(int)
    features, bands, truth = [], [], []
    for month in range(66):
        missing = .038 + .030 * (age == 12) + .023 * np.sin(.4 * month + (np.arange(n) // 2)[:, None])
        unknown = masking.binomial(stock, missing)
        seen = stock - unknown
        total, lost, long = stock.sum(1), unknown.sum(1), seen[:, 12]
        near = seen[:, 6:12].sum(1)
        features.append(np.column_stack((total/pop, total, near/total, long/total, lost/total)))
        bands.append(np.column_stack((long, long + lost)))
        truth.append(stock[:, 12].copy())
        if month == 65:
            break
        rate = q[:, month, (age >= 6).astype(int)] + outcome.uniform(-.012, .012, (n, 1))
        survive = outcome.binomial(stock, np.clip(rate, 0, 1))
        stock = np.column_stack((np.zeros(n, int), survive[:, :-1]))
        stock[:, 12] += survive[:, 12]
        stock[:, AGE] += outcome.poisson(entry[:, month])
    return dict(features=np.stack(features, axis=1), bands=np.stack(bands, axis=1),
                truth=np.stack(truth, axis=1), matched=matched, sampled_entries=aux, q=q, entry=entry)


def origin_inputs(data):
    f = data["features"]
    x = np.concatenate([f[:, ORIGINS + k] for k in (-2, -1, 0)], axis=-1)
    norm = 100 / f[:, ORIGINS, 1]
    stock = 100 * np.stack((f[:, ORIGINS, 2] + f[:, ORIGINS, 3], f[:, ORIGINS, 4]), axis=-1)
    t = ORIGINS[:, None] + np.arange(-H, 0)
    q = data["matched"][:, t].mean(2) / 120
    e = data["sampled_entries"][:, t].mean(2) * norm[..., None] / .30
    return x, np.concatenate((q, e), axis=-1), stock, norm


def path_labels(data, norm, truth=False):
    t = ORIGINS[:, None] + np.arange(H)
    q, e = (data["q"], data["entry"]) if truth else (data["matched"] / 120, data["sampled_entries"] / .30)
    return np.concatenate((q[:, t], e[:, t] * norm[..., None, None]), axis=-1)


def physical(path):
    return np.concatenate((np.clip(path[..., :2], 0, 1), np.maximum(0, path[..., 2:])), axis=-1)


def joint_paths(mean, residual):
    return physical(mean[..., None, :, :] + residual)


def backward(stock, low, high):
    endpoints = []
    ages = np.arange(13)
    for i, theta in enumerate((low, high)):
        p = np.zeros((*theta.shape[:-2], 13))
        p[..., 12] = 1
        v = np.zeros(theta.shape[:-2])
        for t in reversed(range(H)):
            v += (p[..., AGE] * theta[..., t, 2:]).sum(-1)
            p = p[..., np.minimum(ages+1, 12)] * theta[..., t, (ages >= 6).astype(int)]
        endpoints.append(v + p[..., 6] * (stock[..., 0] + i * stock[..., 1]))
    return np.stack(endpoints, axis=-1)


def forward(stock, low, high):
    ends = []
    rates = (np.arange(13) >= 6).astype(int)
    for i, theta in enumerate((low, high)):
        c = np.zeros((*theta.shape[:-2], 13))
        c[..., 6] = stock[..., 0] + i * stock[..., 1]
        for t in range(H):
            s = c * theta[..., t, rates]
            c[..., 1:] = s[..., :-1]
            c[..., 0] = 0
            c[..., 12] += s[..., 12]
            c[..., AGE] += theta[..., t, 2:]
        ends.append(c[..., 12])
    return np.stack(ends, axis=-1)


def checked(stock, low, high):
    bounds = backward(stock, low, high)
    error = np.max(np.abs(bounds - forward(stock, low, high)))
    if error > 1e-10:
        raise AssertionError("forward and backward scenarios disagree")
    return bounds, float(error)


def ridge(x, y):
    x_mu, x_sd = x.mean(0), np.maximum(x.std(0), 1e-8)
    z = (x - x_mu) / x_sd
    b = np.linalg.solve(z.T @ z + .03 * len(z) * np.eye(z.shape[-1]), z.T @ y)
    return x_mu, x_sd, y.mean(0), b


def rate_mean(info, model, estimates):
    x, recent, _, _ = info
    latent = np.tanh((x-model.mx)/model.sx @ model.w[0] + model.w[1])
    pooled = np.concatenate((x, recent), axis=-1)
    full = np.concatenate((pooled, latent), axis=-1)
    rates = {"fixed": np.repeat(recent[..., None, :], H, axis=-2)}
    for name, features in (("pooled", pooled), ("latent", full)):
        if name in estimates:
            m, s, b, w = estimates[name]
            rates[name] = physical(((features-m)/s @ w + b).reshape((*x.shape[:-1], H, 5)))
    return (pooled, full), rates


def box(recent, norm):
    n = 120 * H
    q, entry = recent[..., :2], recent[..., 2:]
    exposure = .30 * H / norm[..., None]
    delta = np.concatenate((1.65*np.sqrt(q*(1-q)/n)+.015,
                            1.65*np.sqrt(exposure*entry+1)/exposure+.15*entry), axis=-1)
    return [np.repeat(physical(recent + sign*delta)[..., None, :], H, axis=-2) for sign in (-1, 1)]


def joined(features, rates):
    return np.concatenate((features, rates.reshape((*rates.shape[:-2], H*5))), axis=-1)


def predict(info, model, estimates, heads, residuals):
    x, recent, stock, norm = info
    (_, f), rates = rate_mean(info, model, estimates)
    center = model.predict(gate.neural.flat(x))[:, 1].reshape(x.shape[:-1])
    raw, envelopes, checks = {}, {}, {}

    def interval(lo, hi):
        return gate.calibrate(np.stack((lo, center, hi), axis=-1), 0.)

    for name, theta in rates.items():
        x_mean, x_sd, intercept, weights = heads[name]
        w = np.maximum(0, (joined(f, theta)-x_mean)/x_sd @ weights + intercept)
        raw[name+"-stat"] = interval(center-w[..., 0], center+w[..., 1])
        flat = theta.reshape(-1, H, 5)
        sflat = stock.reshape(-1, 2)
        aggregate = [[], [], [], []]
        maximum = 0.
        for i in range(0, len(flat), 256):
            paths = joint_paths(flat[i:i+256], residuals[name])
            b, error = checked(sflat[i:i+256, None], paths, paths)
            maximum = max(maximum, error)
            values = (np.quantile(b[..., 0], .05, axis=-1), np.quantile(b[..., 1], .95, axis=-1),
                      b[..., 0].min(-1), b[..., 1].max(-1))
            for acc, value in zip(aggregate, values):
                acc.append(value)
        lo, hi, slo, shi = [np.concatenate(a).reshape(center.shape) for a in aggregate]
        raw[name+"-joint"] = interval(lo, hi)
        envelopes[name] = np.stack((slo, shi), axis=-1)
        checks[name] = maximum
    bounds, checks["box"] = checked(stock, *box(recent, norm))
    raw["fixed-box"] = interval(bounds[..., 0], bounds[..., 1])
    return raw, rates, envelopes, checks


def sample(n, seed):
    r = np.random.default_rng(seed)
    return np.arange(0, n, 2) + r.integers(0, 2, n//2), r.integers(0, len(ORIGINS), n//2)


def digest(items):
    return gate.fingerprint([x for group in items.values() for x in group])


def fit(seed, train, dev, cal):
    x, _, _, norm = train
    cut = lambda a: a[:, -24:]
    features = gate.neural.flat(cut(x))
    y = gate.neural.flat(cut(train.labels))
    model = gate.neural.Model(features, y, np.zeros_like(y), seed).fit("none", 0.)
    (pooled, full), _ = rate_mean(train, model, {})
    parameters = {name: ridge(gate.neural.flat(cut(f)), cut(train.paths).reshape(-1, H*5))
                  for name, f in (("pooled", pooled), ("latent", full))}
    _, estimates = rate_mean(train, model, parameters)
    mid = model.predict(features)[:, 1]
    heads = {name: gate.fit_ridge(gate.neural.flat(cut(joined(full, paths))), mid, y)
             for name, paths in estimates.items()}
    ix = sample(SPLITS[1][1], 861121)
    _, projected = rate_mean(dev, model, parameters)
    library = {name: dev.paths[ix] - paths[ix] for name, paths in projected.items()}
    raw, _, _, errors = predict(cal, model, parameters, heads, library)
    iy = sample(SPLITS[2][1], 861123)
    offsets = {name: gate.offset(band[iy], cal.labels[iy]) for name, band in raw.items()}
    record = dict(model=model.fingerprint(), estimates=digest(parameters), widths=digest(heads),
                  library_sha=gate.fingerprint(list(library.values())), offsets=offsets, error=errors)
    return (model, parameters, heads, library), record


class Training(tuple):
    """Assemble historical labels only for fitting, scenario development or calibration."""
    def __new__(cls, data):
        values = super().__new__(cls, origin_inputs(data))
        values.labels = data["bands"][:, ORIGINS + H] * values[-1][..., None]
        values.paths = path_labels(data, values[-1])
        return values


def evaluate(bank, y):
    rows, metrics, pair = [], {}, {}
    n = len(y["stable"])//2
    draws = np.random.default_rng(861127).integers(0, n, (2000, n))
    keys = ("coverage", "width", "score", "median_mae")
    for tag, scenario, keep in (("stable", "stable", ORIGINS >= 0),
                                ("onset", "stress", ORIGINS == 48),
                                ("sustained", "stress", ORIGINS >= 48)):
        truth = y[scenario][:, keep]
        for arm in ARMS:
            for variant in ("raw", "cal"):
                prefix = lambda seed: f"{scenario}-{seed}-{variant}"
                block = []
                for seed in gate.neural.SEEDS:
                    lo, mid, hi = np.moveaxis(bank[f"{prefix(seed)}-{arm}"][:, keep], -1, 0)
                    np.testing.assert_array_equal(mid, bank[f"{prefix(seed)}-fixed-stat"][:, keep, 1])
                    assert np.all((lo >= 0) & (lo <= mid) & (mid <= hi))
                    width = hi-lo
                    loss = width + 20*np.maximum(0, np.maximum(lo-truth, truth-hi))
                    block.append(np.stack(((lo <= truth) & (truth <= hi), width, loss, abs(mid-truth)), -1))
                m = np.mean(block, 0).reshape(n, 2, -1, 4).mean((1, 2))
                rows.append(dict(scenario=tag, arm=arm, variant=variant, **dict(zip(keys, m.mean(0)))))
                if variant == "cal":
                    metrics[tag, arm] = m
        for a, b in [*((m+"-joint", m+"-stat") for m in LEARNERS),
                     ("pooled-joint", "fixed-joint"), ("latent-joint", "pooled-joint"), ("fixed-joint", "fixed-box")]:
            delta = metrics[tag, a] - metrics[tag, b]
            ci = np.percentile(delta[draws].mean(1), [2.5, 97.5], axis=0)
            pair[f"{tag}:{a}:{b}"] = {k: [float(d), float(l), float(u)] for k, d, l, u in zip(keys, delta.mean(0), *ci)}
    return rows, metrics, pair


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    groups = [Training(simulate(*s)) for s in SPLITS[:3]]
    fits = {seed: fit(seed, *groups) for seed in gate.neural.SEEDS}
    gate.write_json(out/"fit-lock.json", dict(settings={k:r for k, (_, r) in fits.items()}, splits=SPLITS,
        source={str(p.relative_to(HERE.parent)):gate.sha(p) for p in
                (HERE/"DESIGN.md", Path(__file__), Path(gate.__file__), Path(gate.neural.__file__))},
        numpy=np.__version__))
    tests = {name: simulate(*SPLITS[-1], shock=(name=="stress")) for name in ("stable", "stress")}
    info = {name: origin_inputs(d) for name, d in tests.items()}
    onset = ORIGINS == 48
    for a, b in zip(info["stable"], info["stress"]):
        np.testing.assert_array_equal(a[:, onset], b[:, onset])
    bank, estimates, envelopes, errors = {}, {}, {}, {}
    for tag, origin in info.items():
        for seed, (model, lock) in fits.items():
            prefix = f"{tag}-{seed}"
            raw, rates, bounds, error = predict(origin, *model)
            errors[prefix] = error
            for arm, r in raw.items():
                bank[f"{prefix}-raw-{arm}"] = r
                bank[f"{prefix}-cal-{arm}"] = gate.calibrate(r, lock["offsets"][arm])
            estimates.update({f"{prefix}-{k}": v for k, v in rates.items()})
            envelopes.update({f"{prefix}-{k}": v for k, v in bounds.items()})
    for seed in gate.neural.SEEDS:
        for arm in ARMS:
            np.testing.assert_array_equal(bank[f"stable-{seed}-cal-{arm}"][:, onset], bank[f"stress-{seed}-cal-{arm}"][:, onset])
    np.savez_compressed(out/"forecasts.npz", **bank, **{f"scenario-{k}":v for k,v in envelopes.items()})
    np.savez_compressed(out/"transitions.npz", **estimates)
    gate.write_json(out/"prediction-lock.json", {p:gate.sha(out/p) for p in ("fit-lock.json", "forecasts.npz", "transitions.npz")})
    y = {tag: d["truth"][:, ORIGINS + H] * info[tag][-1] for tag, d in tests.items()}
    laws = {tag:path_labels(d, info[tag][-1], truth=True) for tag, d in tests.items()}
    np.savez_compressed(out/"truth.npz", **y, **{f"law-{k}":v for k,v in laws.items()})
    rows, metrics, paired = evaluate(bank, y)
    recovery = {}
    for tag, name, keep in (("stable","stable", ORIGINS >= 0), ("onset","stress",onset), ("sustained","stress", ORIGINS >= 48)):
        for arm in LEARNERS:
            errors_rates = np.mean([abs(estimates[f"{name}-{seed}-{arm}"][:, keep]-laws[name][:, keep])
                                    for seed in gate.neural.SEEDS], axis=(0,1,2,3))
            recovery[f"{tag}-{arm}"] = dict(zip(("retention_short", "retention_long", "entry_0", "entry_9", "entry_12"), errors_rates))
    def wins(a, b):
        p = paired[f"stable:{a}:{b}"]
        return bool(metrics["stable", a][:, 0].mean() >= .85 and p["coverage"][0] >= -.03 and
                    p["width"][2] < 0 and p["score"][2] < 0)
    def recover(a, b):
        r, s = recovery[f"stable-{a}"], recovery[f"stable-{b}"]
        return bool(r["retention_long"] < s["retention_long"] and r["entry_9"]+r["entry_12"] <= s["entry_9"]+s["entry_12"])
    verdict = dict(structural={m:wins(m+"-joint",m+"-stat") for m in LEARNERS},
                   learned=wins("pooled-joint","fixed-joint") and recover("pooled","fixed"),
                   latent=wins("latent-joint","pooled-joint") and recover("latent","pooled"),
                   stress={a:bool(all(metrics[t,a][:,0].mean() >= .85 for t in ("onset","sustained"))) for a in ARMS})
    gate.write_json(out/"verdict.json", dict(gates=verdict, paired=paired, recovery_mae=recovery, forward_error=errors,
        scenario_width={k:float((v[...,1]-v[...,0]).mean()) for k,v in envelopes.items()}))
    with (out/"summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New directory for local forecasts and scores")
    run(parser.parse_args().output)
