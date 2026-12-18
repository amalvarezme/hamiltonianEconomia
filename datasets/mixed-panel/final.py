"""Development re-runs R1 to R8 of proposal r17 on the declared hybrid (operator approval 2026-12-18).

The declared configuration (r17, Ec. 2 to Ec. 6): arch.py arm "LSTNet core + highway" (LSTNet's
convolutional-recurrent core and autoregressive highway, country and group embeddings, seasonal levels
started from the training data, loss scaled by each country's seasonal-naive error) with the pandemic
weight of Ec. 6: targets in the flagged quarters keep weight 1 / kappa^2 (covid.py "downweight").
Same folds, seeds, labels, ridge-start rule, inner epoch selection and refit as arch.py.

Per fold Y, this script writes, in posthoc.py's format so explain.py, uncertainty.py and explain3.py read it:
- rows.csv: per country, origin and horizon the seed-mean prediction ("final"), the three seeds, the
  Monte Carlo dropout mean and sd (50 passes of the trained nets with the core's own dropout 0.2, the
  passes pooled over seeds), the split into linear highway ("skip" column), core ("deep") and seasonal
  term, the country scale, and the prediction with seasonal levels started at zero ("zero_start", R3);
- shapley.npz: exact group Shapley values over posthoc.py's nine groups (R5), seed-averaged;
- profiles.npz: learned seasonal levels S = G[group] + D[country] per seed (R4);
- predictions.csv: one row per seed and arm in the compete.py format ("final", "zero start", and on
  folds 2021-2022 "exclude 2020-21": pandemic-era targets removed from training, inner year moved back).
Options:
- --profile-only: train on every target before 2023 (inner selection on 2022) and save the profiles
  only; nothing is evaluated and no target from 2023 onward is built (R4, "trained through 2022").
- --hold GROUP: group-out (R8): the group's economies contribute no training or inner-validation
  target; only that group is scored, as predictions.csv with arm "final, group out".
- --zero-start (r18): the declared configuration starts the seasonal levels at zero; the comparison arm
  and rows column are then "data start".
- --full-weight: pandemic targets at full weight (R1 contrast); writes predictions.csv with arm "full weight" only.
Usage: <venv python> final.py OUT --fold Y [--hold GROUP | --profile-only] [--zero-start]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import torch as t

import arch
import covid as cv
import mixed as m
import posthoc as ph
import seasonal as sz

ARM = "LSTNet core + highway"
PASSES = 50
INIT = True          # --zero-start (r18, 2026-12-18): seasonal levels start at zero; the comparison arm is then "data start"


def profile(net):
    with t.no_grad():
        return (net.G[[m.GROUPS.index(m.s.GROUP[c]) for c in m.COUNTRY]] + net.D[list(m.COUNTRY.values())]).numpy()


def components(net, b):
    with t.no_grad():
        lin = net.ar(b[0][:, -arch.ln.HW:, 0])
        deep = net.head(t.cat([net.encode(b[0]), net.country(b[2]), net.group(b[3])], 1))
        seas = net.seasonal(b[2], b[3], b[4])
    return lin.numpy(), deep.numpy(), seas.numpy()


def setup(d, year, arm="downweight", hold=None):
    """Training, inner and evaluation sets of fold `year` with the pandemic rule of `arm`."""
    n = len(d["y"])
    keep = np.array([hold is None or m.s.GROUP[c] != hold for c, _ in d["keys"]])
    inner = year - 1
    while arm == "exclude 2020-21" and inner in (2020, 2021):
        inner -= 1
    tr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * year and keep[k]])
    itr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * inner and keep[k]])
    y_tr0, y_ev = sz.labels(d, year)                        # year 2023 (profile-only): no label in y_ev
    y_in0, y_iv0 = sz.labels(d, inner)
    y_tr, y_in, y_iv = (cv.mask(d, y, arm) for y in (y_tr0, y_in0, y_iv0))
    iva = np.array([k for k in range(n) if (~np.isnan(y_iv[k])).any() and keep[k]])
    ev = np.array([k for k in range(n) if (~np.isnan(y_ev[k])).any() and (hold is None or not keep[k])], dtype=int)
    stats, istats = m.fit_stats(d, tr), m.fit_stats(d, itr)
    Fi, nfe = m.ridge_features(d, itr, istats, sz.KIND)
    Fv, _ = m.ridge_features(d, iva, istats, sz.KIND)
    lam = min(m.RIDGE, key=lambda l: np.nanmean(np.abs(Fv @ m.ridge(Fi, y_in[itr], l, nfe) - y_iv[iva])))
    W, Wi = m.ridge(m.ridge_features(d, tr, stats, sz.KIND)[0], y_tr[tr], lam, nfe), m.ridge(Fi, y_in[itr], lam, nfe)
    cw, k2 = cv.weights(d, tr, y_tr, arm)
    icw, _ = cv.weights(d, itr, y_in, arm)
    return dict(tr=tr, itr=itr, iva=iva, ev=ev, y_tr=y_tr, y_in=y_in, y_iv=y_iv, y_ev=y_ev, stats=stats,
                istats=istats, W=W, Wi=Wi, cw=cw, icw=icw, kappa2=k2, inner=inner)


def other():
    return "zero start" if INIT else "data start"


def train(d, s, seed, init=None):
    init = INIT if init is None else init
    _, chosen = arch.fit(d, s["itr"], s["y_in"], s["iva"], s["y_iv"], s["istats"], seed, s["Wi"], 300, ARM,
                         init=init, cw=s["icw"])
    net, _ = arch.fit(d, s["tr"], s["y_tr"], None, None, s["stats"], seed, s["W"], chosen, ARM, init=init, cw=s["cw"])
    net.eval()
    return net, chosen


def emit(d, year, s, model, seed, pred, chosen, rows):
    for i, k in enumerate(s["ev"]):
        c, o = d["keys"][k]
        for j, h in enumerate(m.H):
            if not np.isnan(s["y_ev"][k, j]):
                rows.append(dict(fold=year, model=model, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
                                 y=round(float(s["y_ev"][k, j] + d["base"][k]), 4),
                                 pred=round(float(pred[i, j] + d["base"][k]), 4), epochs=chosen))


def evaluate(d, year):
    s = setup(d, year)
    b = ph.tensors(d, s["ev"], s["stats"], d["y"])
    scale = sz.scales(d, s["tr"], s["y_tr"])
    preds, zeros, parts, phis, empties, mc, prof, rows = [], [], [], [], [], [], {}, []
    for seed in m.SEEDS:
        net, chosen = train(d, s, seed)
        with t.no_grad():
            p = net.forward_all(*b[:7]).numpy()
        preds.append(p)
        emit(d, year, s, "final", seed, p, chosen, rows)
        parts.append(components(net, b))
        phi, empty, full = ph.shapley(net, d, s["ev"], s["stats"])
        assert np.allclose(phi.sum(1), full - empty, atol=1e-4) and np.allclose(full, p, atol=1e-4)
        phis.append(phi)
        empties.append(empty)
        prof[f"final|{seed}"] = profile(net)
        net.train()
        with t.no_grad():
            mc += [net.forward_all(*b[:7]).numpy() for _ in range(PASSES)]
        z, zc = train(d, s, seed, init=not INIT)
        with t.no_grad():
            zp = z.forward_all(*b[:7]).numpy()
        zeros.append(zp)
        emit(d, year, s, other(), seed, zp, zc, rows)
        prof[f"{other()}|{seed}"] = profile(z)
    if year in (2021, 2022):
        x = setup(d, year, "exclude 2020-21")
        for seed in m.SEEDS:
            net, chosen = train(d, x, seed)
            with t.no_grad():
                emit(d, year, s, "exclude 2020-21", seed, net.forward_all(*b[:7]).numpy(), chosen, rows)
    preds, zeros, mc, parts = np.array(preds), np.array(zeros), np.array(mc), np.array(parts).mean(0)
    out = []
    for i, k in enumerate(s["ev"]):
        c, o = d["keys"][k]
        for j, h in enumerate(m.H):
            if np.isnan(s["y_ev"][k, j]):
                continue
            base = d["base"][k]
            out.append(dict(fold=year, country=c, group=m.s.GROUP[c], origin=o, h=h, y=round(float(s["y_ev"][k, j] + base), 4),
                            pred=round(float(preds[:, i, j].mean() + base), 4),
                            **{f"seed{q}": round(float(preds[n_, i, j] + base), 4) for n_, q in enumerate(m.SEEDS)},
                            mc_mean=round(float(mc[:, i, j].mean() + base), 4), mc_sd=round(float(mc[:, i, j].std()), 4),
                            skip=round(float(parts[0, i, j]), 4), deep=round(float(parts[1, i, j]), 4),
                            seasonal=round(float(parts[2, i, j]), 4), scale=round(float(scale[d["country"][k]]), 4),
                            **{other().replace(" ", "_"): round(float(zeros[:, i, j].mean() + base), 4)}))
    keys = np.array([f"{d['keys'][k][0]}|{d['keys'][k][1]}" for k in s["ev"]])
    sh = dict(keys=keys, phi=np.array(phis).mean(0), empty=np.array(empties).mean(0), y=s["y_ev"][s["ev"]])
    return out, rows, sh, prof, dict(kappa2=round(s["kappa2"], 3))


def group_out(d, year, hold, arm="downweight", model="final, group out"):
    s = setup(d, year, arm, hold=hold)
    if not len(s["ev"]):
        return []
    b = ph.tensors(d, s["ev"], s["stats"], d["y"])
    rows = []
    for seed in m.SEEDS:
        net, chosen = train(d, s, seed)
        with t.no_grad():
            emit(d, year, s, model, seed, net.forward_all(*b[:7]).numpy(), chosen, rows)
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    a.add_argument("--hold")
    a.add_argument("--profile-only", action="store_true")
    a.add_argument("--zero-start", action="store_true")
    a.add_argument("--full-weight", action="store_true")
    o = a.parse_args()
    INIT = not o.zero_start
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    d = sz.prepare()
    meta = dict(fold=o.fold, arm=ARM, pandemic_rule="downweight", hold=o.hold, passes=PASSES, season_init=INIT)
    if o.profile_only:
        assert o.fold == 2023
        s = setup(d, 2023)
        prof = {f"final|{seed}": profile(train(d, s, seed)[0]) for seed in m.SEEDS}
        out.mkdir(parents=True)
        np.savez_compressed(out / "profiles.npz", countries=np.array(list(m.COUNTRY)), **prof)
        meta["kappa2"] = round(s["kappa2"], 3)
    elif o.hold or o.full_weight:
        rows = (group_out(d, o.fold, o.hold) if o.hold else
                group_out(d, o.fold, None, "include", "full weight"))
        out.mkdir(parents=True)
        if rows:
            write_csv(out / "predictions.csv", rows)
    else:
        rows_ph, rows, sh, prof, info = evaluate(d, o.fold)
        out.mkdir(parents=True)
        write_csv(out / "rows.csv", rows_ph)
        write_csv(out / "predictions.csv", rows)
        np.savez_compressed(out / "shapley.npz", groups=np.array(ph.NAMES), horizons=np.array(m.H), **sh)
        np.savez_compressed(out / "profiles.npz", countries=np.array(list(m.COUNTRY)), **prof)
        meta.update(info)
    meta["code"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(meta, indent=1) + "\n")
