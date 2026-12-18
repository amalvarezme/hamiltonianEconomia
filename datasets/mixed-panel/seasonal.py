"""Seasonal structure inside the hybrid model, without preprocessing the target.

Same samples, folds and label rules as mixed.py (development targets only; train before the fold
year, select on the previous year with separate labels, refit). Arms, all with every input:

- network: the mixed.py network (repeated here for exact parity).
- network + seasonal: adds S[c, season(o+h)] - S[c, season(o)], with S = G[group] + D[country];
  D is shrunk toward the group (penalty lam_D |D|^2), G toward zero. Architecture + regularization.
- network + seasonal, unshrunk: lam_D = 0 (purely local seasonal pattern).
- network + seasonal + scaled loss: squared error divided by the country's squared seasonal-naive
  error on its training samples (scale-free loss; volatile countries do not dominate).
- pooled ridge: mixed.py's ridge with country effects, every input.
- pooled ridge + country seasonal effects: adds country x target-season dummies per horizon,
  shrunk 10x as country effects are (the linear analogue of the seasonal arm).

Usage: <venv python> seasonal.py OUT --fold Y [...]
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

ARMS = {"network": None, "network + seasonal": dict(lam=.1, scaled=False),
        "network + seasonal, unshrunk": dict(lam=0., scaled=False),
        "network + seasonal + scaled loss": dict(lam=.1, scaled=True)}
KIND = "all inputs"


class SeasonalNet(m.Net):
    def __init__(self, *args, lam=.1, **kw):
        super().__init__(*args, **kw)
        self.G = t.nn.Parameter(t.zeros(len(m.GROUPS), 4))
        self.D = t.nn.Parameter(t.zeros(len(m.COUNTRY) + 1, 4))
        self.lam = lam

    def seasonal(self, country, group, season0):
        S = self.G[group] + self.D[country]                                   # [n, 4]
        q0 = season0
        cols = [S.gather(1, ((q0 + h) % 4)[:, None])[:, 0] - S.gather(1, q0[:, None])[:, 0] for h in m.H]
        return t.stack(cols, 1)

    def penalty(self):
        return self.lam * self.D.square().mean() + .01 * self.G.square().mean()


def labels(d, year):
    """Training labels before `year`; validation labels dated in `year`."""
    q = np.array([[o + h for h in m.H] for _, o in d["keys"]])
    return np.where(q < 4 * year, d["y"], np.nan), np.where((q >= 4 * year) & (q < 4 * year + 4), d["y"], np.nan)


def scales(d, idx, y):
    """Per-country RMS of the seasonal-naive change error on the training labels (floor 0.1 pp)."""
    out = np.ones(len(m.COUNTRY) + 1)
    for c in set(d["country"][idx]):
        k = idx[d["country"][idx] == c]
        e = (y[k] - d["snaive"][k])[~np.isnan(y[k] - d["snaive"][k])]
        if len(e) >= 4:
            out[c] = max(float(np.sqrt(np.mean(e ** 2))), .1)
    return out


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, arm, epochs):
    t.manual_seed(seed)
    spec = ARMS[arm]

    def tensors(idx, y):
        z, _ = m.design(d, idx, stats)
        flat, _ = m.ridge_features(d, idx, stats, KIND)
        return (t.tensor(z, dtype=t.float32), t.tensor(flat, dtype=t.float32), t.tensor(d["country"][idx]),
                t.tensor(d["group"][idx]), t.tensor(d["season0"][idx]), t.tensor(y[idx], dtype=t.float32))
    a = tensors(tr, y_tr)
    net = (m.Net if spec is None else SeasonalNet)(a[0].shape[-1], a[1].shape[-1], "attention", W0,
                                                   **({} if spec is None else dict(lam=spec["lam"])))
    w = t.ones(len(tr))
    if spec and spec["scaled"]:
        w = t.tensor(1. / scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
        w = w / w.mean()

    def predict(b):
        p = net(*b[:4])
        return p + net.seasonal(b[2], b[3], b[4]) if spec is not None else p
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = tensors(va, y_va) if va is not None else None
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        ok = ~t.isnan(a[5])
        loss = (((predict(a) - t.nan_to_num(a[5])).square() * ok).sum(1) * w).sum() / ok.sum()
        loss = loss + .01 * net.country.weight.square().mean() + (net.penalty() if spec is not None else 0.)
        loss.backward()
        opt.step()
        if b is not None:
            net.eval()
            with t.no_grad():
                s = m.masked_mae(predict(b), b[5]).item()
            if s < best:
                best, chosen = s, ep
    return net, chosen, lambda idx: predict(tensors(idx, d["y"])).detach().numpy().astype(float)


def ridge_seasonal(d, idx, stats, y, lam):
    """Pooled ridge + country effects + country x target-season dummies, one fit per horizon."""
    F, nfe = m.ridge_features(d, idx, stats, KIND)
    W = []
    for j, h in enumerate(m.H):
        cs = np.zeros((len(idx), (len(m.COUNTRY) + 1) * 4))
        cs[np.arange(len(idx)), d["country"][idx] * 4 + (d["season0"][idx] + h) % 4] = 1.
        W.append(m.ridge(np.concatenate([F, cs], 1), y[idx][:, [j]], lam, nfe + cs.shape[1]))
    return W


def ridge_seasonal_predict(d, idx, stats, W):
    F, _ = m.ridge_features(d, idx, stats, KIND)
    out = []
    for j, h in enumerate(m.H):
        cs = np.zeros((len(idx), (len(m.COUNTRY) + 1) * 4))
        cs[np.arange(len(idx)), d["country"][idx] * 4 + (d["season0"][idx] + h) % 4] = 1.
        out.append(np.concatenate([F, cs], 1) @ W[j][:, 0])
    return np.stack(out, 1)


def evaluate(d, year):
    n = len(d["y"])
    tr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * year])
    itr = np.array([k for k in range(n) if d["keys"][k][1] + 1 < 4 * (year - 1)])
    y_tr, y_ev = labels(d, year)
    y_in, y_iv = labels(d, year - 1)
    ev = np.array([k for k in range(n) if (~np.isnan(y_ev[k])).any()])
    iva = np.array([k for k in range(n) if (~np.isnan(y_iv[k])).any()])
    stats, istats = m.fit_stats(d, tr), m.fit_stats(d, itr)
    rows = []

    def emit(model, seed, pred):
        for i, k in enumerate(ev):
            c, o = d["keys"][k]
            for j, h in enumerate(m.H):
                if not np.isnan(y_ev[k, j]) and not np.isnan(pred[i, j]):
                    rows.append(dict(fold=year, model=model, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
                                     y=round(float(y_ev[k, j] + d["base"][k]), 4), pred=round(float(pred[i, j] + d["base"][k]), 4)))

    Fi, nfe = m.ridge_features(d, itr, istats, KIND)
    Fv, _ = m.ridge_features(d, iva, istats, KIND)
    err = lambda P: np.nanmean(np.abs(P - y_iv[iva]))
    lam = min(m.RIDGE, key=lambda l: err(Fv @ m.ridge(Fi, y_in[itr], l, nfe)))
    W, Wi = m.ridge(m.ridge_features(d, tr, stats, KIND)[0], y_tr[tr], lam, nfe), m.ridge(Fi, y_in[itr], lam, nfe)
    emit("pooled ridge", 0, m.ridge_features(d, ev, stats, KIND)[0] @ W)
    lam_s = min(m.RIDGE, key=lambda l: err(ridge_seasonal_predict(d, iva, istats, ridge_seasonal(d, itr, istats, y_in, l))))
    emit("pooled ridge + country seasonal effects", 0,
         ridge_seasonal_predict(d, ev, stats, ridge_seasonal(d, tr, stats, y_tr, lam_s)))
    for arm in ARMS:
        for seed in m.SEEDS:
            _, chosen, _ = fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, arm, 300)
            _, _, predict = fit(d, tr, y_tr, None, None, stats, seed, W, arm, chosen)
            emit(arm, seed, predict(ev))
    return rows


def prepare():
    panel = m.load()
    d = m.samples(panel, m.RATES + m.STRUCTURE + m.FLOWS)
    d["season0"] = np.array([o % 4 for _, o in d["keys"]])
    sn = np.full_like(d["y"], np.nan)
    for i, (c, o) in enumerate(d["keys"]):
        for j, h in enumerate(m.H):
            r = panel.get((c, o + h - 4))
            if r is not None and not np.isnan(r["une15"]):
                sn[i, j] = r["une15"] - d["base"][i]
    d["snaive"] = sn
    return d


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, action="append", required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    d = prepare()
    rows = [r for y in o.fold for r in evaluate(d, y)]
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(folds=o.fold, arms=list(ARMS), code=code), indent=1) + "\n")
