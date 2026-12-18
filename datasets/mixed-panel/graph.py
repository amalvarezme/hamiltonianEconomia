"""Learned country graphs inside the mixed network (development targets only).

All arms extend the best in-model seasonal arm of seasonal.py (seasonal term + scaled loss) and use
the same samples, folds, label rules, inner selection and refit. Countries interact only through the
windows that end at the same origin o, so no arm sees data dated after o.

- base: seasonal.py's "network + seasonal + scaled loss".
- + attention graph: each country's encoding attends over the other countries present at the origin
  (self excluded), with a learned static country bias B[c, c'] added to the scores. The graph is the
  attention matrix, averaged over origins.
- + port-Hamiltonian graph: each country's encoding gives a latent state z_c in R^k; at an origin the
  latents evolve as dz = (J - R) grad H(z), H = |z|^2 / 2, with J = W - W^T skew (circulation, a
  directed signed graph) and R = diag(r) + Lap(S) positive semidefinite (S >= 0 symmetric: the
  synchronization graph, its Laplacian dissipates differences between linked countries). One step per
  quarter by the Cayley map, which is passive for any such J, R (energy cannot grow). The forecast term
  is a readout of z(o+h) - z(o). L1 penalties keep both graphs sparse.

Writes predictions.csv and graphs.npz (per seed: J, S, mean attention, country order).
Usage: <venv python> graph.py OUT --fold Y [...]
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
import seasonal as sz

ARMS = ("base", "+ attention graph", "+ port-Hamiltonian graph")
N = len(m.COUNTRY) + 1
K = 4
SPARSE = 1e-3


class GraphNet(sz.SeasonalNet):
    def __init__(self, *args, mode="base", **kw):
        super().__init__(*args, lam=.1, **kw)
        self.mode = mode
        w = self.embed.out_features
        if mode == "+ attention graph":
            self.q, self.k, self.v = (t.nn.Linear(w, w, bias=False) for _ in range(3))
            self.B = t.nn.Parameter(t.zeros(N, N))
            self.out = t.nn.Linear(w, len(m.H))
        elif mode == "+ port-Hamiltonian graph":
            self.P = t.nn.Linear(w, K)
            self.W = t.nn.Parameter(.01 * t.randn(N, N))
            self.S = t.nn.Parameter(t.full((N, N), -3.))
            self.r = t.nn.Parameter(t.full((N,), -2.))
            self.out = t.nn.Linear(K, 1)
        if mode != "base":
            t.nn.init.zeros_(self.out.weight)
            t.nn.init.zeros_(self.out.bias)
        self.last = {}

    def encode(self, z):
        e = self.enc(self.embed(z) + self.pos)
        return (e[0] if self.gru else e)[:, -1]

    def forward_all(self, z, flat, country, group, season0, slot, n_slots):
        h = self.encode(z)
        base = self.skip(flat) + self.head(t.cat([h, self.country(country), self.group(group)], 1))
        base = base + self.seasonal(country, group, season0)
        if self.mode == "base":
            return base
        present = t.zeros(n_slots, N, dtype=t.bool)
        present[slot, country] = True
        pair = present[:, :, None] & present[:, None, :] & ~t.eye(N, dtype=t.bool)
        if self.mode == "+ attention graph":
            Hs = t.zeros(n_slots, N, h.shape[1]).index_put((slot, country), h)
            s = self.q(Hs) @ self.k(Hs).transpose(1, 2) / h.shape[1] ** .5 + self.B
            a = t.softmax(s.masked_fill(~pair, -1e9), -1) * pair.any(-1, keepdim=True)
            self.last = dict(attention=a.detach(), present=present)
            return base + self.out((a @ self.v(Hs))[slot, country])
        Z = t.zeros(n_slots, N, K).index_put((slot, country), self.P(h))
        J = (self.W - self.W.T) * pair
        S = t.nn.functional.softplus(self.S + self.S.T) * pair
        R = t.diag_embed(S.sum(-1) + t.nn.functional.softplus(self.r)) - S
        A = J - R
        I = t.eye(N).expand_as(A)
        T = t.linalg.solve(I - A / 2, I + A / 2)
        Zh, cols = Z, []
        for _ in m.H:
            Zh = T @ Zh
            cols.append(self.out(Zh - Z)[..., 0])
        self.last = dict(J=J.detach(), S=S.detach(), present=present)
        return base + t.stack(cols, -1)[slot, country]

    def penalty(self):
        p = super().penalty()
        if self.mode == "+ attention graph":
            p = p + SPARSE * self.B.abs().mean()
        elif self.mode == "+ port-Hamiltonian graph":
            p = p + SPARSE * (self.W.abs().mean() + t.nn.functional.softplus(self.S).mean())
        return p


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, mode, epochs):
    t.manual_seed(seed)

    def tensors(idx, y):
        z, _ = m.design(d, idx, stats)
        flat, _ = m.ridge_features(d, idx, stats, sz.KIND)
        origins = np.array([d["keys"][k][1] for k in idx])
        _, slot = np.unique(origins, return_inverse=True)
        return (t.tensor(z, dtype=t.float32), t.tensor(flat, dtype=t.float32), t.tensor(d["country"][idx]),
                t.tensor(d["group"][idx]), t.tensor(d["season0"][idx]), t.tensor(slot), int(slot.max()) + 1,
                t.tensor(y[idx], dtype=t.float32))
    a = tensors(tr, y_tr)
    net = GraphNet(a[0].shape[-1], a[1].shape[-1], "attention", W0, mode=mode)
    w = t.tensor(1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
    w = w / w.mean()
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = tensors(va, y_va) if va is not None else None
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
    return net, chosen, tensors


def evaluate(d, year, graphs):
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
    rows = []
    for mode in ARMS:
        for seed in m.SEEDS:
            _, chosen, _ = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, mode, 300)
            net, _, tensors = fit(d, tr, y_tr, None, None, stats, seed, W, mode, chosen)
            net.eval()
            with t.no_grad():
                b = tensors(ev, d["y"])
                pred = net.forward_all(*b[:7]).numpy().astype(float)
                if mode != "base":
                    net.forward_all(*tensors(tr, y_tr)[:7])          # graphs over the training origins
                    g = {k: v.numpy() for k, v in net.last.items()}
                    if "attention" in g:
                        g["attention"] = g["attention"].sum(0) / np.maximum(g["present"].sum(0)[:, None], 1)
                    graphs[f"{year}|{mode}|{seed}|" + ("attention" if "attention" in g else "J")] = \
                        g.get("attention", g.get("J"))
                    if "S" in g:
                        graphs[f"{year}|{mode}|{seed}|S"] = g["S"]
            for i, k in enumerate(ev):
                c, o = d["keys"][k]
                for j, h in enumerate(m.H):
                    if not np.isnan(y_ev[k, j]):
                        rows.append(dict(fold=year, model=mode, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
                                         y=round(float(y_ev[k, j] + d["base"][k]), 4),
                                         pred=round(float(pred[i, j] + d["base"][k]), 4)))
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, action="append", required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    d = sz.prepare()
    graphs = {}
    rows = [r for y in o.fold for r in evaluate(d, y, graphs)]
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    order = [c for c, _ in sorted(m.COUNTRY.items(), key=lambda kv: kv[1])]
    np.savez_compressed(out / "graphs.npz", countries=np.array(["-"] + order), **graphs)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(folds=o.fold, arms=list(ARMS), code=code), indent=1) + "\n")
