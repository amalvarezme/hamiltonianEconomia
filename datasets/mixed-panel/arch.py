"""Architecture factorial for the pooled hybrid (operator request 2026-12-18: explore the hybrid with the
LSTNet core, keep the current hybrid as the base, and compare, to show how performance changes with the
architecture).

Two factors, everything else as the current hybrid (seasonfix.py arm "init": country and group embeddings,
seasonal levels S = G[group] + D[country] started from the training data, scaled loss, same folds, seeds,
labels, inner epoch selection and refit):

- core: "attention" (the current one-layer attention encoder over the embedded window, last state) or
  "LSTNet" (lstnet.LSTNet's convolution, GRU and skip GRU with period 4, dropout 0.2, on the raw window);
- linear: "ridge" (the current linear skip on the flattened window, season dummies and country effects,
  warm-started from ridge) or "highway" (LSTNet's autoregressive highway: a linear map from the last four
  standardized unemployment rates, channel 0).

The arm "attention + ridge" is the current hybrid and must reproduce seasonfix.py's "init" predictions
(same seeds, same parameter creation order). The plain LSTNet (lstnet.py) is the reference without
embeddings and seasonal term.
Usage: <venv python> arch.py OUT --fold Y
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
import lstnet as ln
import mixed as m
import posthoc as ph
import seasonal as sz

ARMS = {"attention + ridge": ("attention", "ridge"), "LSTNet core + ridge": ("LSTNet", "ridge"),
        "attention + highway": ("attention", "highway"), "LSTNet core + highway": ("LSTNet", "highway")}


class ArchNet(g.GraphNet):
    """GraphNet in base mode with a swappable core and linear term; the current hybrid when both are default."""

    def __init__(self, n_in, n_flat, W0, core="attention", linear="ridge"):
        super().__init__(n_in, n_flat, "attention", W0, mode="base")
        self.core, self.linear = core, linear
        if core == "LSTNet":
            self.lst = ln.LSTNet(n_in)
            width = ln.HID + ln.PERIOD * ln.HID
            self.head = t.nn.Linear(width + 12, len(m.H))
            t.nn.init.zeros_(self.head.weight)
            t.nn.init.zeros_(self.head.bias)
        if linear == "highway":
            self.ar = t.nn.Linear(ln.HW, len(m.H))

    def encode(self, z):
        if self.core == "attention":
            return super().encode(z)
        L = self.lst
        n, T, _ = z.shape
        c = L.drop(t.relu(L.conv(z.transpose(1, 2)))).transpose(1, 2)
        _, r = L.gru(c)
        steps = T // L.period
        s = c[:, T - steps * L.period:].reshape(n, steps, L.period, -1).transpose(1, 2).reshape(n * L.period, steps, -1)
        _, s = L.skip(s)
        return t.cat([L.drop(r[-1]), L.drop(s[-1].reshape(n, -1))], 1)

    def forward_all(self, z, flat, country, group, season0, slot=None, n_slots=None):
        lin = self.skip(flat) if self.linear == "ridge" else self.ar(z[:, -ln.HW:, 0])
        h = self.encode(z)
        return lin + self.head(t.cat([h, self.country(country), self.group(group)], 1)) + self.seasonal(country, group, season0)


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, epochs, arm, init=True, cw=None):
    """init: seasonal levels start from the data (default) or at zero; cw: per-cell loss weights [n_tr, 4]."""
    core, linear = ARMS[arm]
    t.manual_seed(seed)
    a = ph.tensors(d, tr, stats, y_tr)
    net = ArchNet(a[0].shape[-1], a[1].shape[-1], W0, core, linear)
    if init:
        G0, D0 = ph.season_init(d, tr, stats, y_tr, W0)
        with t.no_grad():
            net.G.copy_(t.tensor(G0, dtype=t.float32))
            net.D.copy_(t.tensor(D0, dtype=t.float32))
    w = t.tensor(1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
    w = w / w.mean()
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = ph.tensors(d, va, stats, y_va) if va is not None else None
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


def evaluate(d, year, arms=tuple(ARMS)):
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
    rows = []
    for arm in arms:
        for seed in m.SEEDS:
            _, chosen = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, arm)
            net, _ = fit(d, tr, y_tr, None, None, stats, seed, W, chosen, arm)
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
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    rows = evaluate(sz.prepare(), o.fold)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, arms=ARMS, code=code), indent=1) + "\n")
