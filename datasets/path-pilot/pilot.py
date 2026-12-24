"""Origin-based folds for PSANH, its arms and the comparators; the rules are in DESIGN.md.

Usage: PYTHONPATH=<target>/src <venv python> pilot.py run OUTDIR ARM[&ARM] [...] [--seeds N] [--folds FIRST LAST]
"""
import argparse
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch as t

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "mixed-panel"), str(HERE.parent / "psanh-variants-pilot")]
import covid as cv  # noqa: E402
import lstnet as ln  # noqa: E402
import mixed as m  # noqa: E402
import posthoc as ph  # noqa: E402
import seasonal as sz  # noqa: E402
from variants import Variant  # noqa: E402

DELTA, HALF_LIFE = .5, 40.
ARMS = {"psanh": {}, "recency": dict(recency=True), "highway8": dict(lags=8), "country-highway": dict(dev=.1),
        "huber": dict(loss="huber"), "absolute": dict(loss="absolute"), "no-group": dict(known="none"),
        "decay": dict(decay=.1), "dropout": dict(drop=.4), "ridge-line": dict(ridge=True)}
CLOSED = "comparators"


class Net(Variant):
    def __init__(self, *args, ridge=False, drop=None, **kw):
        super().__init__(*args, **kw)
        self.ridge = ridge
        if drop is not None:
            self.lst.drop.p = drop

    def forward_all(self, z, flat, country, group, season0, slot=None, n_slots=None):
        out = super().forward_all(z, flat, country, group, season0)
        return out - self.ar(z[:, -self.lags:, 0]) + self.skip(flat) if self.ridge else out


def fit(d, tr, y_tr, va, y_va, stats, seed, W0, epochs, cw, recency=False, loss="squared", decay=.01, **net_args):
    t.manual_seed(seed)
    a = ph.tensors(d, tr, stats, y_tr)
    net = Net(a[0].shape[-1], a[1].shape[-1], W0, **net_args)
    G0, D0 = ph.season_init(d, tr, stats, y_tr, W0)
    with t.no_grad():
        net.G.copy_(t.tensor(G0, dtype=t.float32))
        net.D.copy_(t.tensor(D0, dtype=t.float32))
    raw = 1. / sz.scales(d, tr, y_tr)[d["country"][tr]] ** 2
    if recency:
        origin = np.array([d["keys"][k][1] for k in tr])
        raw = raw * .5 ** ((origin.max() - origin) / HALF_LIFE)
    w = t.tensor(raw, dtype=t.float32)
    unit = w.mean()
    w = w / unit
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=decay)
    b = ph.tensors(d, va, stats, y_va) if va is not None else None
    y, ok = t.nan_to_num(a[7]), ~t.isnan(a[7])
    okw = ok.float() if cw is None else ok * t.tensor(cw, dtype=t.float32)
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        e = net.forward_all(*a[:7]) - y
        if loss == "squared":
            cost = ((e.square() * okw).sum(1) * w).sum() / ok.sum()
        else:
            s = e * (w * unit).sqrt()[:, None]                      # error over the economy's own scale
            cell = 2 * t.nn.functional.huber_loss(s, t.zeros_like(s), reduction="none", delta=DELTA) if loss == "huber" else s.abs()
            cost = (cell * okw).sum() / unit / ok.sum()
        (cost + .01 * net.country.weight.square().mean() + net.penalty()).backward()
        opt.step()
        if b is not None:
            net.eval()
            with t.no_grad():
                v = m.masked_mae(net.forward_all(*b[:7]), b[7]).item()
            if v < best:
                best, chosen = v, ep
    net.eval()
    return net, chosen


def setup(d, year):
    """Everything of fold `year` is fitted on targets before `year`; the inner models on targets before `year` - 1."""
    assert m.CUTOFF == 4 * 2023 and year <= 2022
    q = np.array([[o + h for h in m.H] for _, o in d["keys"]])
    first = q[:, 0]
    before = lambda y: np.where(q < 4 * y, d["y"], np.nan)
    tr, itr = np.where(first < 4 * year)[0], np.where(first < 4 * (year - 1))[0]
    y_tr, y_in = before(year), before(year - 1)
    of = lambda y: np.where((first >= 4 * y) & (first < 4 * y + 4))[0]
    ev, iva = of(year), of(year - 1)
    iva = iva[(~np.isnan(y_tr[iva])).any(1)]
    assert np.nanmax(np.where(np.isnan(y_tr[tr]), np.nan, q[tr])) <= min(d["keys"][k][1] for k in ev)
    assert np.nanmax(np.where(np.isnan(y_in[itr]), np.nan, q[itr])) <= min(d["keys"][k][1] for k in iva)
    stats, istats = m.fit_stats(d, tr), m.fit_stats(d, itr)
    Fi, nfe = m.ridge_features(d, itr, istats, sz.KIND)
    Fv, _ = m.ridge_features(d, iva, istats, sz.KIND)
    lam = min(m.RIDGE, key=lambda l: np.nanmean(np.abs(Fv @ m.ridge(Fi, y_in[itr], l, nfe) - y_tr[iva])))
    W, Wi = m.ridge(m.ridge_features(d, tr, stats, sz.KIND)[0], y_tr[tr], lam, nfe), m.ridge(Fi, y_in[itr], lam, nfe)
    return dict(tr=tr, itr=itr, iva=iva, ev=ev, y_tr=y_tr, y_in=y_in, stats=stats, istats=istats, W=W, Wi=Wi,
                cw=cv.weights(d, tr, y_tr, "downweight")[0], icw=cv.weights(d, itr, y_in, "downweight")[0])


def options(names):
    out = {}
    for name in names.split("&"):
        out.update(ARMS[name])
    return out


def forecasts(d, s, arm, seeds):
    ev = s["ev"]
    if arm == CLOSED:
        from Unemployment_Forecast import families as F
        ns, panel = SimpleNamespace(m=m, sz=sz), m.load()
        base = d["base"][ev][:, None]
        yield "Persistence", 0, np.zeros((len(ev), 4))
        yield "Seasonal naive", 0, d["snaive"][ev]
        yield "Ridge", 0, m.ridge_features(d, ev, s["stats"], sz.KIND)[0] @ s["W"]
        yield "Gradient boosting", 0, F.predict_boosting(ns, d, ev, s["stats"], F.fit_boosting(ns, d, s["tr"], s["y_tr"], s["stats"]))
        yield "SARIMA", 0, np.stack([F.sarima_path(F.country_series(panel, *d["keys"][k]), d["keys"][k][1]) for k in ev]) - base
        return
    for seed in range(801, 801 + seeds):
        if arm == "lstnet":
            _, n = ln.fit(d, s["itr"], s["y_in"], s["iva"], s["y_tr"], s["istats"], seed, 300)
            net, _ = ln.fit(d, s["tr"], s["y_tr"], None, None, s["stats"], seed, n)
            net.eval()
            with t.no_grad():
                yield "LSTNet", seed, net(ln.inputs(d, ev, s["stats"], d["y"])[0]).numpy()
        else:
            o = options(arm)
            _, n = fit(d, s["itr"], s["y_in"], s["iva"], s["y_tr"], s["istats"], seed, s["Wi"], 300, s["icw"], **o)
            net, _ = fit(d, s["tr"], s["y_tr"], None, None, s["stats"], seed, s["W"], n, s["cw"], **o)
            with t.no_grad():
                yield arm, seed, net.forward_all(*ph.tensors(d, ev, s["stats"], d["y"])[:7]).numpy()


def one(out, arm, year, seeds):
    d = sz.prepare()
    s = setup(d, year)
    rows = [dict(fold=year, model=model, seed=seed, country=d["keys"][k][0], origin=d["keys"][k][1], h=h,
                 y=round(float(d["y"][k, j] + d["base"][k]), 4), pred=round(float(p[i, j] + d["base"][k]), 4))
            for model, seed, p in forecasts(d, s, arm, seeds) for i, k in enumerate(s["ev"]) for j, h in enumerate(m.H)
            if not np.isnan(d["y"][k, j]) and not np.isnan(p[i, j])]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=("run", "one"))
    a.add_argument("out", type=Path)
    a.add_argument("arms", nargs="+")
    a.add_argument("--seeds", type=int, default=3)
    a.add_argument("--folds", type=int, nargs=2, default=(2012, 2022))
    a.add_argument("--jobs", type=int, default=20)
    o = a.parse_args()
    if o.mode == "one":
        one(o.out, o.arms[0], o.folds[0], o.seeds)
        raise SystemExit
    o.out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")

    def job(j):
        arm, y = j
        f = o.out / f"{arm}-{y}.csv"
        return 0 if f.exists() else subprocess.run([sys.executable, __file__, "one", str(f), arm, "--seeds", str(o.seeds),
                                                    "--folds", str(y), str(y)], env=env).returncode
    jobs = [(arm, y) for y in range(o.folds[1], o.folds[0] - 1, -1) for arm in o.arms]
    with ThreadPoolExecutor(o.jobs) as ex:
        codes = list(ex.map(job, jobs))
    print("failed:", [j for j, c in zip(jobs, codes) if c] or "none")
