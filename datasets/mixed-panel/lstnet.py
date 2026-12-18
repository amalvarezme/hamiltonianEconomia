"""Pooled LSTNet comparator for the mixed panel (operator request 2026-12-18: add LSTNet as a comparator).

LSTNet (Lai et al., SIGIR 2018; pool reference 2507.01979 applies it to labour-market series) on the same
windows, folds, seeds, labels and scaled loss as the hybrid (seasonfix.py arm "init"), so the contrast is
architecture only:

- a 1-D convolution over the eight-quarter window (kernel 3, same padding, 32 channels, ReLU, dropout 0.2),
- a GRU over the convolved sequence (32 units, last state),
- a skip GRU over states four quarters apart (period p = 4, the seasonal period; 32 units),
- a linear head on [GRU state; skip-GRU states] for the four horizons,
- the autoregressive highway: a linear map from the last four standardized values of the unemployment
  rate (input channel 0, une15) to the four horizons, added to the head.

No country or group embedding and no seasonal term: one global model, as LSTNet is published. Training as
the hybrid: AdamW lr 0.005, weight decay 0.01, full batch, loss weighted by 1/sigma_c^2 (seasonal-naive RMS
of the country, normalized), epoch count chosen on the year before the fold (max 300), then refitted.
Targets and predictions are the change from the origin, written back as levels like seasonfix.py.
Usage: <venv python> lstnet.py OUT --fold Y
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

HID, KERNEL, PERIOD, HW, DROP, EPOCHS = 32, 3, 4, 4, .2, 300
MODEL = "LSTNet (pooled)"


class LSTNet(t.nn.Module):
    def __init__(self, n_in, n_out=len(m.H), hid=HID, period=PERIOD, hw=HW):
        super().__init__()
        self.period, self.hw = period, hw
        self.conv = t.nn.Conv1d(n_in, hid, KERNEL, padding=KERNEL // 2)
        self.gru = t.nn.GRU(hid, hid, batch_first=True)
        self.skip = t.nn.GRU(hid, hid, batch_first=True)
        self.drop = t.nn.Dropout(DROP)
        self.head = t.nn.Linear(hid + period * hid, n_out)
        self.ar = t.nn.Linear(hw, n_out)

    def forward(self, z):
        n, T, _ = z.shape
        c = self.drop(t.relu(self.conv(z.transpose(1, 2)))).transpose(1, 2)        # [n, T, hid]
        _, r = self.gru(c)
        r = self.drop(r[-1])
        steps = T // self.period
        s = c[:, T - steps * self.period:].reshape(n, steps, self.period, -1)        # [n, steps, p, hid]
        s = s.transpose(1, 2).reshape(n * self.period, steps, -1)                  # one sequence per phase
        _, s = self.skip(s)
        s = self.drop(s[-1].reshape(n, -1))
        return self.head(t.cat([r, s], 1)) + self.ar(z[:, -self.hw:, 0])


def inputs(d, idx, stats, y):
    z, _ = m.design(d, idx, stats)
    return t.tensor(z, dtype=t.float32), t.tensor(y[idx], dtype=t.float32)


def fit(d, tr, y_tr, va, y_va, stats, seed, epochs):
    t.manual_seed(seed)
    z, y = inputs(d, tr, stats, y_tr)
    net = LSTNet(z.shape[-1])
    w = t.tensor(1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2, dtype=t.float32)
    w = w / w.mean()
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    val = inputs(d, va, stats, y_va) if va is not None else None
    ok = ~t.isnan(y)
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        loss = (((net(z) - t.nan_to_num(y)).square() * ok).sum(1) * w).sum() / ok.sum()
        loss.backward()
        opt.step()
        if val is not None:
            net.eval()
            with t.no_grad():
                s = m.masked_mae(net(val[0]), val[1]).item()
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
    zev, _ = inputs(d, ev, stats, d["y"])
    rows = []
    for seed in m.SEEDS:
        _, chosen = fit(d, itr, y_in, iva, y_iv, istats, seed, EPOCHS)
        net, _ = fit(d, tr, y_tr, None, None, stats, seed, chosen)
        net.eval()
        with t.no_grad():
            pred = net(zev).numpy()
        for i, k in enumerate(ev):
            c, o = d["keys"][k]
            for j, h in enumerate(m.H):
                if not np.isnan(y_ev[k, j]):
                    rows.append(dict(fold=year, model=MODEL, seed=seed, country=c, group=m.s.GROUP[c], origin=o, h=h,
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
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, model=MODEL, hidden=HID, kernel=KERNEL, period=PERIOD,
                                                  highway=HW, dropout=DROP, max_epochs=EPOCHS, code=code), indent=1) + "\n")
