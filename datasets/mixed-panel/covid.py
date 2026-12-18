"""How should the hybrid treat the COVID segment in training? (operator request 2026-12-18)

Only folds whose training labels reach the pandemic differ: 2021 (trained on targets before 2021) and 2022
(trained on targets before 2022, inner selection on 2021). Folds 2012-2020 are unaffected by construction.
Arms, everything else as posthoc.py (init default, same seeds, inner epoch selection and refit):

- include: current treatment; COVID targets are trained on, the regime flag (2020Q2-2021Q1) is an input.
- exclude flagged: training and inner-validation labels whose target quarter is flagged (2020Q2-2021Q1) are
  dropped, for the ridge warm start, the seasonal initialization and the network alike.
- exclude 2020-21: same, for every target dated 2020Q1-2021Q4; the inner selection year steps back to 2019
  when the usual one (fold - 1) falls inside the window.
- downweight: flagged targets stay, with loss weight 1/kappa^2, kappa^2 = mean squared scaled
  seasonal-naive change error of flagged training cells over that of the other training cells (a
  volatility-scaling treatment in the spirit of Lenza and Primiceri); the ridge warm start is unweighted.

Writes predictions.csv (per seed) and run.json. Usage: <venv python> covid.py OUT --fold Y
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import torch as t

import mixed as m
import posthoc as ph
import seasonal as sz

ARMS = ("include", "exclude flagged", "exclude 2020-21", "downweight")
WIDE = set(range(2020 * 4, 2022 * 4))                     # 2020Q1..2021Q4


def target_q(d):
    return np.array([[o + h for h in m.H] for _, o in d["keys"]])


def mask(d, y, arm):
    if arm not in ("exclude flagged", "exclude 2020-21"):
        return y
    win = m.COVID if arm == "exclude flagged" else WIDE
    return np.where(np.isin(target_q(d), list(win)), np.nan, y)


def kappa2(d, idx, y):
    """Variance ratio of flagged to other training cells, on seasonal-naive errors scaled by country."""
    sc = sz.scales(d, idx, y)[d["country"][idx]][:, None]
    e = ((y[idx] - d["snaive"][idx]) / sc) ** 2
    flag = np.isin(target_q(d)[idx], list(m.COVID))
    ok = ~np.isnan(e)
    if not (ok & flag).any():
        return 1.
    return float(np.mean(e[ok & flag]) / np.mean(e[ok & ~flag]))


def weights(d, idx, y, arm):
    if arm != "downweight":
        return None, 1.
    k2 = kappa2(d, idx, y)
    flag = np.isin(target_q(d)[idx], list(m.COVID))
    return np.where(flag, 1. / k2, 1.), k2


def evaluate(d, year):
    n = len(d["y"])
    tr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * year])
    y_tr0, y_ev = sz.labels(d, year)
    ev = np.array([k for k in range(n) if (~np.isnan(y_ev[k])).any()])
    b = ph.tensors(d, ev, m.fit_stats(d, tr), d["y"])
    rows, info = [], {}
    for arm in ARMS:
        inner = year - 1
        while arm == "exclude 2020-21" and inner in (2020, 2021):
            inner -= 1                                    # the inner year must have labels left
        itr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * inner])
        y_in0, y_iv0 = sz.labels(d, inner)
        y_tr, y_in, y_iv = mask(d, y_tr0, arm), mask(d, y_in0, arm), mask(d, y_iv0, arm)
        iva = np.array([k for k in range(n) if (~np.isnan(y_iv[k])).any()])
        stats, istats = m.fit_stats(d, tr), m.fit_stats(d, itr)
        Fi, nfe = m.ridge_features(d, itr, istats, sz.KIND)
        Fv, _ = m.ridge_features(d, iva, istats, sz.KIND)
        lam = min(m.RIDGE, key=lambda l: np.nanmean(np.abs(Fv @ m.ridge(Fi, y_in[itr], l, nfe) - y_iv[iva])))
        W, Wi = m.ridge(m.ridge_features(d, tr, stats, sz.KIND)[0], y_tr[tr], lam, nfe), m.ridge(Fi, y_in[itr], lam, nfe)
        cw, k2 = weights(d, tr, y_tr, arm)
        icw, _ = weights(d, itr, y_in, arm)
        info[arm] = dict(inner_year=inner, lam=lam, kappa2=round(k2, 3))
        for seed in m.SEEDS:
            _, chosen = ph.fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, None, cw=icw)
            net, _ = ph.fit(d, tr, y_tr, None, None, stats, seed, W, chosen, None, cw=cw)
            net.eval()
            with t.no_grad():
                pred = net.forward_all(*b[:7]).numpy()
            for i, k in enumerate(ev):
                c, o = d["keys"][k]
                for j, h in enumerate(m.H):
                    if not np.isnan(y_ev[k, j]):
                        rows.append(dict(fold=year, model=arm, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
                                         y=round(float(y_ev[k, j] + d["base"][k]), 4),
                                         pred=round(float(pred[i, j] + d["base"][k]), 4), epochs=chosen))
    return rows, info


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    rows, info = evaluate(sz.prepare(), o.fold)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, arms=list(ARMS), info=info, code=code), indent=1) + "\n")
