"""Post-hoc explanation and uncertainty for the mixed network (development targets only).

Per rolling fold Y (same samples, labels, inner selection and refit as graph.py's "base" arm, which is
seasonal.py's "network + seasonal + scaled loss"):

Since 2026-12-18 the seasonal levels start from the training data (fit(init=True), see season_init);
the earlier zero-start runs are kept under Results/posthoc-v0.

1. Base network, 3 seeds: predictions, their split into linear skip, deep term and seasonal term, and
   exact group Shapley values. A coalition keeps the listed input groups; an absent group is set to
   missing, which the network already handles through its masks (flows are missing for every
   non-European country, education for some). "country" absent = unknown country (index 0: no country
   effect, embedding or seasonal deviation; the group pattern stays). The origin season is always known.
   Efficiency holds exactly: sum of the values = prediction - prediction with nothing known.
2. MC dropout network (dropout 0.1 in the encoder and on the deep representation), its own inner epoch
   selection, 50 stochastic passes: mean and standard deviation.
3. Country scale: RMS of the seasonal-naive change error on the fold's training labels.

Writes rows.csv (one row per country, origin, horizon) and shapley.npz. Usage: <venv python> posthoc.py OUT --fold Y
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
import torch as t

import graph as g
import mixed as m
import seasonal as sz

FEATURES = m.RATES + m.STRUCTURE + m.FLOWS
GROUPS = {
    "own unemployment history": ("une15",),
    "youth and prime-age unemployment": ("une1524", "une25"),
    "participation and employment": ("part15", "emp15"),
    "long-term unemployment share": ("ltu12",),
    "education composition": ("share_adv", "share_int", "share_bas"),
    "unemployment by education": ("une_adv", "une_int", "une_bas"),
    "labour-market flows": m.FLOWS,
    "regime flags (break, COVID)": (),
    "country identity": (),
}
NAMES = list(GROUPS)
P_DROP, PASSES = .1, 50


class DropNet(g.GraphNet):
    def __init__(self, *args, **kw):
        super().__init__(*args, mode="base", **kw)
        w = self.embed.out_features
        self.enc = t.nn.TransformerEncoderLayer(w, 2, 2 * w, dropout=P_DROP, batch_first=True)
        self.drop = t.nn.Dropout(P_DROP)

    def encode(self, z):
        return self.drop(super().encode(z))


def tensors(d, idx, stats, y, x=None, country=None):
    dd = dict(d, x=d["x"] if x is None else x, country=d["country"] if country is None else country)
    z, _ = m.design(dd, idx, stats)
    flat, _ = m.ridge_features(dd, idx, stats, sz.KIND)
    _, slot = np.unique([d["keys"][k][1] for k in idx], return_inverse=True)
    return (t.tensor(z, dtype=t.float32), t.tensor(flat, dtype=t.float32), t.tensor(dd["country"][idx]),
            t.tensor(d["group"][idx]), t.tensor(d["season0"][idx]), t.tensor(slot), int(slot.max()) + 1,
            t.tensor(y[idx], dtype=t.float32))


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


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, epochs, cls, init=True, cw=None):
    """graph.fit for the base arm, with a selectable network class.

    init (default since 2026-12-18, operator decision; Results/seasonfix.md): the seasonal levels start from
    season_init instead of zero. init=False reproduces the earlier runs kept under Results/*-v0.
    cw: optional per-cell loss weights [len(tr), horizons] (covid.py); None leaves the loss unchanged.
    """
    t.manual_seed(seed)
    a = tensors(d, tr, stats, y_tr)
    net = cls(a[0].shape[-1], a[1].shape[-1], "attention", W0) if cls is DropNet else \
        g.GraphNet(a[0].shape[-1], a[1].shape[-1], "attention", W0, mode="base")
    if init:
        G0, D0 = season_init(d, tr, stats, y_tr, W0)
        with t.no_grad():
            net.G.copy_(t.tensor(G0, dtype=t.float32))
            net.D.copy_(t.tensor(D0, dtype=t.float32))
    w = t.tensor(1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
    w = w / w.mean()
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = tensors(d, va, stats, y_va) if va is not None else None
    ok = ~t.isnan(a[7])
    okw = ok.float() if cw is None else ok * t.tensor(cw, dtype=t.float32)
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        loss = (((net.forward_all(*a[:7]) - t.nan_to_num(a[7])).square() * okw).sum(1) * w).sum() / ok.sum()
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


def components(net, b):
    """Linear skip, deep term and seasonal term of the base network (they sum to the prediction)."""
    with t.no_grad():
        h = net.encode(b[0])
        skip = net.skip(b[1])
        deep = net.head(t.cat([h, net.country(b[2]), net.group(b[3])], 1))
        seas = net.seasonal(b[2], b[3], b[4])
    return skip.numpy(), deep.numpy(), seas.numpy()


def coalition_value(net, d, ev, stats, keep):
    x = d["x"].copy()
    country = d["country"].copy()
    for gi, name in enumerate(NAMES):
        if gi in keep:
            continue
        if name == "country identity":
            country[ev] = 0
        elif name.startswith("regime"):
            x[np.ix_(ev, range(L), [len(FEATURES), len(FEATURES) + 1])] = np.nan
        else:
            cols = [FEATURES.index(f) for f in GROUPS[name]]
            x[np.ix_(ev, range(L), cols)] = np.nan
    with t.no_grad():
        return net.forward_all(*tensors(d, ev, stats, d["y"], x, country)[:7]).numpy()


L = m.L


def shapley(net, d, ev, stats):
    """Exact Shapley values per sample and horizon: array [n, groups, horizons]."""
    n_g = len(NAMES)
    v = {S: coalition_value(net, d, ev, stats, set(S)) for r in range(n_g + 1)
         for S in itertools.combinations(range(n_g), r)}
    phi = np.zeros((len(ev), n_g, len(m.H)))
    for i in range(n_g):
        rest = [j for j in range(n_g) if j != i]
        for r in range(n_g):
            wgt = math.factorial(r) * math.factorial(n_g - r - 1) / math.factorial(n_g)
            for S in itertools.combinations(rest, r):
                phi[:, i] += wgt * (v[tuple(sorted(S + (i,)))] - v[S])
    return phi, v[()], v[tuple(range(n_g))]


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
    scale = sz.scales(d, tr, y_tr)
    b = tensors(d, ev, stats, d["y"])
    pred, parts, phis, base0 = [], [], [], []
    for seed in m.SEEDS:
        _, chosen = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, None)
        net, _ = fit(d, tr, y_tr, None, None, stats, seed, W, chosen, None)
        net.eval()
        with t.no_grad():
            pred.append(net.forward_all(*b[:7]).numpy())
        parts.append(components(net, b))
        phi, empty, full = shapley(net, d, ev, stats)
        assert np.allclose(phi.sum(1), full - empty, atol=1e-4) and np.allclose(full, pred[-1], atol=1e-4)
        phis.append(phi)
        base0.append(empty)
    mc = []
    for seed in m.SEEDS:
        _, chosen = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, DropNet)
        net, _ = fit(d, tr, y_tr, None, None, stats, seed, W, chosen, DropNet)
        net.train()
        with t.no_grad():
            mc += [net.forward_all(*b[:7]).numpy() for _ in range(PASSES)]
    pred, mc = np.array(pred), np.array(mc)
    parts = np.array(parts).mean(0)
    rows = []
    for i, k in enumerate(ev):
        c, o = d["keys"][k]
        for j, h in enumerate(m.H):
            if np.isnan(y_ev[k, j]):
                continue
            base = d["base"][k]
            rows.append(dict(fold=year, country=c, group=m.s.GROUP[c], origin=o, h=h, y=round(float(y_ev[k, j] + base), 4),
                             pred=round(float(pred[:, i, j].mean() + base), 4),
                             **{f"seed{s}": round(float(pred[q, i, j] + base), 4) for q, s in enumerate(m.SEEDS)},
                             mc_mean=round(float(mc[:, i, j].mean() + base), 4), mc_sd=round(float(mc[:, i, j].std()), 4),
                             skip=round(float(parts[0, i, j]), 4), deep=round(float(parts[1, i, j]), 4),
                             seasonal=round(float(parts[2, i, j]), 4), scale=round(float(scale[d["country"][k]]), 4)))
    keys = np.array([f"{d['keys'][k][0]}|{d['keys'][k][1]}" for k in ev])
    return rows, dict(keys=keys, phi=np.array(phis).mean(0), empty=np.array(base0).mean(0), y=y_ev[ev])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    d = sz.prepare()
    rows, sh = evaluate(d, o.fold)
    out.mkdir(parents=True)
    with open(out / "rows.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(out / "shapley.npz", groups=np.array(NAMES), horizons=np.array(m.H), **sh)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, season_init=True, groups=NAMES, p_drop=P_DROP, passes=PASSES, code=code), indent=1) + "\n")
