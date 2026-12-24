"""PSANH variants and LSTNet with country on development folds; the rules are in DESIGN.md.

Usage: <venv python> variants.py OUT.csv --fold Y --arm NAME [--arm NAME ...]
"""
from __future__ import annotations

import argparse
import copy
import csv
import sys
from pathlib import Path

import numpy as np
import torch as t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mixed-panel"))
import arch  # noqa: E402
import final  # noqa: E402
import mixed as m  # noqa: E402
import posthoc as ph  # noqa: E402
import seasonal as sz  # noqa: E402

N = len(m.COUNTRY) + 1
DELTA, INCREMENT, HALF_LIFE, DECAY = .5, .5, 40., .98
ARMS = {
    "psanh": {}, "huber": dict(huber=True), "path": dict(path=True), "recency": dict(recency=True),
    "highway8": dict(lags=8), "country-highway-weak": dict(dev=.1), "country-highway-strong": dict(dev=10.),
    "ema": dict(ema=True), "lstnet+country": dict(season=False, weight=False), "lstnet+country+weight": dict(season=False),
    "no-country-embedding": dict(known="group"), "no-embeddings": dict(known="none"), "no-country": dict(known="group", own=False),
    "country-live": dict(live=True), "lstnet+country-live": dict(season=False, weight=False, live=True),
}


class Variant(arch.ArchNet):
    def __init__(self, n_in, n_flat, W0, lags=4, dev=None, season=True, known="both", own=True, live=False):
        super().__init__(n_in, n_flat, W0, *arch.ARMS[final.ARM])
        self.lags, self.dev, self.season, self.own = lags, dev, season, own
        self.use_country, self.use_group = float(known == "both"), float(known != "none")
        if live:                                                       # from zero, embedding and head never move
            g = t.Generator().manual_seed(t.initial_seed())            # leaves the other starting values as they were
            with t.no_grad():
                self.country.weight.normal_(generator=g)
                self.country.weight[0] = 0.
        if not own:
            self.D.requires_grad_(False)                               # season by group only
        if lags != 4:
            self.ar = t.nn.Linear(lags, len(m.H))
        if dev is not None:
            self.shift = t.nn.Parameter(t.zeros(N, lags, len(m.H)))

    def forward_all(self, z, flat, country, group, season0, slot=None, n_slots=None):
        past = z[:, -self.lags:, 0]
        out = self.ar(past) + self.head(
            t.cat([self.encode(z), self.use_country * self.country(country), self.use_group * self.group(group)], 1))
        if self.dev is not None:
            out = out + t.einsum("nl,nlh->nh", past, self.shift[country])
        return out + self.seasonal(country, group, season0) if self.season else out

    def penalty(self):
        p = super().penalty() if self.season else t.zeros(())
        return p if self.dev is None else p + self.dev * self.shift.square().mean()


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, epochs, cw, huber=False, path=False, recency=False, ema=False, weight=True,
        **net_args):
    t.manual_seed(seed)
    a = ph.tensors(d, tr, stats, y_tr)
    net = Variant(a[0].shape[-1], a[1].shape[-1], W0, **net_args)
    if net.season:
        G0, D0 = ph.season_init(d, tr, stats, y_tr, W0)
        with t.no_grad():
            net.G.copy_(t.tensor(G0, dtype=t.float32))
            if net.own:
                net.D.copy_(t.tensor(D0, dtype=t.float32))
    raw = 1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2
    if recency:
        origin = np.array([d["keys"][k][1] for k in tr])
        raw = raw * .5 ** ((origin.max() - origin) / HALF_LIFE)
    w = t.tensor(raw, dtype=t.float32)
    unit = w.mean()
    w = w / unit
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = ph.tensors(d, va, stats, y_va) if va is not None else None
    y, ok = t.nan_to_num(a[7]), ~t.isnan(a[7])
    okw = ok.float() if cw is None or not weight else ok * t.tensor(cw, dtype=t.float32)
    pair, pairw = ok[:, 1:] & ok[:, :-1], t.minimum(okw[:, 1:], okw[:, :-1])
    mean = copy.deepcopy(net) if ema else net
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        e = net.forward_all(*a[:7]) - y
        if huber:
            s = e * (w * unit).sqrt()[:, None]                         # error over the economy's own scale
            cell = 2 * t.nn.functional.huber_loss(s, t.zeros_like(s), reduction="none", delta=DELTA) / unit
            loss = (cell * okw).sum() / ok.sum()
        else:
            loss = ((e.square() * okw).sum(1) * w).sum() / ok.sum()
        if path:
            loss = loss + INCREMENT * (((e[:, 1:] - e[:, :-1]).square() * pair * pairw).sum(1) * w).sum() / pair.sum()
        loss = loss + .01 * net.country.weight.square().mean() + net.penalty()
        loss.backward()
        opt.step()
        if ema:
            rate = min(DECAY, ep / (ep + 9.))
            with t.no_grad():
                for p, q in zip(mean.parameters(), net.parameters()):
                    p.mul_(rate).add_(q, alpha=1 - rate)
        if b is not None:
            mean.eval()
            with t.no_grad():
                s = m.masked_mae(mean.forward_all(*b[:7]), b[7]).item()
            if s < best:
                best, chosen = s, ep
    mean.eval()
    return mean, chosen


def options(names):
    """The options of one arm, or of a combination written NAME&NAME."""
    out = {}
    for name in names.split("&"):
        out.update(ARMS[name])
    return out


def evaluate(d, year, arms):
    assert m.CUTOFF == 4 * 2023 and year <= 2022
    s = final.setup(d, year)
    b = ph.tensors(d, s["ev"], s["stats"], d["y"])
    rows = []
    for arm in arms:
        for seed in m.SEEDS:
            o = options(arm)
            _, chosen = fit(d, s["itr"], s["y_in"], s["iva"], s["y_iv"], s["istats"], seed, s["Wi"], 300, s["icw"], **o)
            net, _ = fit(d, s["tr"], s["y_tr"], None, None, s["stats"], seed, s["W"], chosen, s["cw"], **o)
            with t.no_grad():
                pred = net.forward_all(*b[:7]).numpy()
            for i, k in enumerate(s["ev"]):
                c, q = d["keys"][k]
                for j, h in enumerate(m.H):
                    if not np.isnan(s["y_ev"][k, j]):
                        rows.append(dict(fold=year, model=arm, seed=seed, country=c, origin=q, h=h,
                                         y=round(float(s["y_ev"][k, j] + d["base"][k]), 4),
                                         pred=round(float(pred[i, j] + d["base"][k]), 4), epochs=chosen))
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    a.add_argument("--arm", action="append", required=True)
    o = a.parse_args()
    if Path(o.out).exists():
        raise FileExistsError(o.out)
    rows = evaluate(sz.prepare(), o.fold, o.arm)
    with open(o.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
