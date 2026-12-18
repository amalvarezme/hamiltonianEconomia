"""Seasonal correction for the mixed network (operator approval 2026-12-17: test it for Colombia and Peru).

Diagnosis: the seasonal parameters (S = G[group] + D[country], seasonal.py) start at zero and, with
early stopping at lr 0.005, stay far below the true amplitude (Colombia learned 0.70 pp against a mean
1-quarter change of +2.05 pp in Q1 and -1.31 pp in Q2). Arms, everything else as posthoc.py's base:

- base: unchanged.
- init: S starts from the training data. The h=1 residual of the ridge warm start (the linear skip's
  initial weights) is averaged by country and target quarter, de-drifted (the four means sum to zero),
  turned into season levels by a cumulative sum and centred; G = the group mean of those levels,
  D = country level - G. Only training labels are used.
- own lr: seasonal parameters (G, D) use lr 0.05, the rest 0.005.
- init + own lr.
Usage: <venv python> seasonfix.py OUT --fold Y
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import torch as t

import graph as g
import mixed as m
import posthoc as ph
import seasonal as sz

ARMS = {"base": (False, False), "init": (True, False), "own lr": (False, True), "init + own lr": (True, True)}
SEASON_LR = .05


def season_init(d, idx, stats, y, W):
    """Group and country season levels from the h=1 residual of the linear warm start."""
    F, _ = m.ridge_features(d, idx, stats, sz.KIND)
    res = y[idx, 0] - F @ W[:, 0]
    q1 = (d["season0"][idx] + 1) % 4
    n_c = len(m.COUNTRY) + 1
    level = np.zeros((n_c, 4))
    for c in set(d["country"][idx]):
        means = np.zeros(4)
        for q in range(4):
            ok = (d["country"][idx] == c) & (q1 == q) & ~np.isnan(res)
            means[q] = res[ok].mean() if ok.sum() >= 2 else 0.
        means -= means.mean()                                   # no drift: one year returns to its start
        lv = np.cumsum(means)
        level[c] = lv - lv.mean()
    grp = np.zeros((len(m.GROUPS), 4))
    gof = {c: m.GROUPS.index(m.s.GROUP[name]) for name, c in m.COUNTRY.items()}
    for gi in range(len(m.GROUPS)):
        members = [c for c, gg in gof.items() if gg == gi and level[c].any()]
        if members:
            grp[gi] = level[members].mean(0)
    dev = np.zeros_like(level)
    for c, gi in gof.items():
        if level[c].any():
            dev[c] = level[c] - grp[gi]
    return grp, dev


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, epochs, arm):
    init, own_lr = ARMS[arm]
    t.manual_seed(seed)
    a = ph.tensors(d, tr, stats, y_tr)
    net = g.GraphNet(a[0].shape[-1], a[1].shape[-1], "attention", W0, mode="base")
    if init:
        G0, D0 = season_init(d, tr, stats, y_tr, W0)
        with t.no_grad():
            net.G.copy_(t.tensor(G0, dtype=t.float32))
            net.D.copy_(t.tensor(D0, dtype=t.float32))
    w = t.tensor(1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
    w = w / w.mean()
    seasonal = [net.G, net.D]
    rest = [p for p in net.parameters() if all(p is not q for q in seasonal)]
    groups = [dict(params=rest)] + [dict(params=seasonal, lr=SEASON_LR if own_lr else .005)]
    opt = t.optim.AdamW(groups, lr=.005, weight_decay=.01)
    b = ph.tensors(d, va, stats, y_va) if va is not None else None
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        ok = ~t.isnan(a[7])
        loss = (((net.forward_all(*a[:7]) - t.nan_to_num(a[7])).square() * ok).sum(1) * w).sum() / ok.sum()
        loss = loss + .01 * net.country.weight.square().mean() + net.penalty()
        loss.backward()
        opt.step()
        if b is not None:
            net.eval()
            with t.no_grad():
                s = m.masked_mae(net.forward_all(*b[:7]), b[7]).item()
            if s < best:
                best, chosen = s, ep
    return net, chosen


def evaluate(d, year):
    n = len(d["y"])
    tr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * year])
    itr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * (year - 1)])
    y_tr, y_ev = sz.labels(d, year)
    y_in, y_iv = sz.labels(d, year - 1)
    ev = np.array([k for k in range(n) if (~np.isnan(y_ev[k])).any()])
    iva = np.array([k for k in range(n) if (~np.isnan(y_iv[k])).any()])
    stats, istats = m.fit_stats(d, tr), m.fit_stats(d, itr)
    Fi, nfe = m.ridge_features(d, itr, istats, sz.KIND)
    Fv, _ = m.ridge_features(d, iva, istats, sz.KIND)
    lam = min(m.RIDGE, key=lambda l: np.nanmean(np.abs(Fv @ m.ridge(Fi, y_in[itr], l, nfe) - y_iv[iva])))
    W, Wi = m.ridge(m.ridge_features(d, tr, stats, sz.KIND)[0], y_tr[tr], lam, nfe), m.ridge(Fi, y_in[itr], lam, nfe)
    b = ph.tensors(d, ev, stats, d["y"])
    rows, amp = [], {}
    for arm in ARMS:
        for seed in m.SEEDS:
            _, chosen = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, arm)
            net, _ = fit(d, tr, y_tr, None, None, stats, seed, W, chosen, arm)
            net.eval()
            with t.no_grad():
                pred = net.forward_all(*b[:7]).numpy()
                prof = (net.G[[m.GROUPS.index(m.s.GROUP[c]) for c in m.COUNTRY]] + net.D[list(m.COUNTRY.values())]).numpy()
            amp[f"{arm}|{seed}"] = {c: round(float(p.max() - p.min()), 3) for c, p in zip(m.COUNTRY, prof)}
            for i, k in enumerate(ev):
                c, o = d["keys"][k]
                for j, h in enumerate(m.H):
                    if not np.isnan(y_ev[k, j]):
                        rows.append(dict(fold=year, model=arm, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
                                         y=round(float(y_ev[k, j] + d["base"][k]), 4),
                                         pred=round(float(pred[i, j] + d["base"][k]), 4), epochs=chosen))
    return rows, amp


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    rows, amp = evaluate(sz.prepare(), o.fold)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, arms=list(ARMS), season_lr=SEASON_LR, amplitude=amp,
                                                  code=code), indent=1) + "\n")
