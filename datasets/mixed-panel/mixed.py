"""Mixed-panel exploration: one pooled model, ILOSTAT target, horizons 1-4, development targets only.

A sample is (country, origin o, horizon h): inputs are the 8 quarters ending at o, the target is the
ILOSTAT 15+ unemployment rate at o+h, predicted as a change from the rate at o. Samples whose
target date is 2023Q1 or later are never built. A sample is dropped when a break (survey change or
ILOSTAT break status) falls in (o, o+h]. Breaks inside the window enter as a step flag.

Rolling origin: for fold year Y, models train on samples whose target is dated before Y; ridge
penalties and epoch counts are chosen on year Y-1 (training before Y-1), then refit. Group-out: the
evaluated group contributes no training sample. Usage: <venv python> mixed.py OUT [--groupout] [--fold Y ...]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch as t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "implementations/unemployment-forecast/src"))
from Unemployment_Forecast import baselines, releases  # noqa: E402

import sources as s  # noqa: E402

CUTOFF = 2023 * 4
H = (1, 2, 3, 4)
L = 8
FOLDS = tuple(range(2012, 2023))
SEEDS = (801, 802, 803)
COVID = set(range(2020 * 4 + 1, 2021 * 4 + 1))          # 2020Q2..2021Q1
RATES = ("une15", "une1524", "une25", "part15", "emp15")
STRUCTURE = ("ltu12", "share_adv", "share_int", "share_bas", "une_adv", "une_int", "une_bas")
FLOWS = ("p_EU", "p_EI", "p_UE", "p_UI", "p_IE", "p_IU")
RIDGE = (1e-3, 1e-2, 1e-1, 1., 10.)
COUNTRY = {c: i + 1 for i, c in enumerate(s.COUNTRIES)}
GROUPS = sorted(set(s.GROUP.values()))
t.set_num_threads(1)


def load():
    panel = {}
    for r in csv.DictReader(open(HERE / "panel.csv")):
        panel[r["country"], int(r["quarter"])] = {k: (float(v) if v not in ("", None) else np.nan)
                                                  for k, v in r.items() if k in RATES + STRUCTURE} | {"brk": int(r["brk"])}
    clean, _ = releases.load(releases.SOURCE)
    for (c, q), table in clean.items():
        if (c, q) in panel and q < CUTOFF:
            p = table / table.sum(1, keepdims=True)
            panel[c, q].update(p_EU=p[0, 1], p_EI=p[0, 2], p_UE=p[1, 0], p_UI=p[1, 2], p_IE=p[2, 0], p_IU=p[2, 1])
    return panel


def samples(panel, features):
    """Arrays for every admissible (country, origin): window x [n, L, F], masks, targets dy [n, 4]."""
    X, M, Y, meta = [], [], [], []
    for (c, o) in sorted(panel):
        base = panel[c, o]["une15"]
        if np.isnan(base):
            continue
        dy = np.full(len(H), np.nan)
        for j, h in enumerate(H):
            q = o + h
            if q >= CUTOFF or (c, q) not in panel or any(panel.get((c, k), {}).get("brk") for k in range(o + 1, q + 1)):
                continue
            dy[j] = panel[c, q]["une15"] - base
        if np.isnan(dy).all():
            continue
        x = np.full((L, len(features) + 3), np.nan)
        for i, k in enumerate(range(o - L + 1, o + 1)):
            row = panel.get((c, k))
            if row is None:
                continue
            x[i, :len(features)] = [row.get(f, np.nan) for f in features]
            x[i, len(features):] = [row["brk"], k in COVID, 1.]
        X.append(x)
        Y.append(dy)
        meta.append((c, o))
    X = np.array(X)
    return dict(x=X, y=np.array(Y), keys=meta, country=np.array([COUNTRY[c] for c, _ in meta]),
                group=np.array([GROUPS.index(s.GROUP[c]) for c, _ in meta]),
                season=np.eye(4)[[o % 4 for _, o in meta]], base=np.array([panel[k]["une15"] for k in meta]))


def design(d, idx, stats):
    """Standardized window with masks (missing -> 0), flattened, plus the origin season."""
    x = d["x"][idx]
    mask = ~np.isnan(x)
    z = np.where(mask, (np.nan_to_num(x) - stats[0]) / stats[1], 0.)
    return np.concatenate([z, mask[..., :-3].astype(float)], -1), d["season"][idx]


def fit_stats(d, idx):
    x = d["x"][idx].reshape(-1, d["x"].shape[-1])
    mu, sd = np.nanmean(x, 0), np.nanstd(x, 0)
    mu[-3:], sd[-3:] = 0., 1.
    return np.nan_to_num(mu), np.where(np.nan_to_num(sd) > 1e-6, np.nan_to_num(sd), 1.)


def ridge(F, Y, lam, n_fe):
    """Per-horizon ridge on [F, country one-hot]; penalty lam on slopes and 10 lam on country effects."""
    pen = np.r_[np.zeros(1), np.full(F.shape[1] - 1 - n_fe, lam), np.full(n_fe, 10 * lam)] * len(F)
    W = np.zeros((F.shape[1], Y.shape[1]))
    for j in range(Y.shape[1]):
        ok = ~np.isnan(Y[:, j])
        if ok.sum() < 5:
            continue
        A = np.vstack([F[ok], np.diag(np.sqrt(pen))])
        W[:, j] = np.linalg.lstsq(A, np.r_[Y[ok, j], np.zeros(len(pen))], rcond=None)[0]
    return W


def ridge_features(d, idx, stats, kind):
    z, season = design(d, idx, stats)
    if kind == "rates-only":
        z = z[:, :, :1]                                             # unemployment history alone
    fe = np.eye(len(COUNTRY) + 1)[d["country"][idx]]
    return np.concatenate([np.ones((len(idx), 1)), z.reshape(len(idx), -1), season, fe], 1), fe.shape[1]


class Net(t.nn.Module):
    """Pooled linear skip (warm from ridge) + deep encoder term with country and group embeddings."""

    def __init__(self, n_in, n_flat, encoder, W0, width=16):
        super().__init__()
        self.skip = t.nn.Linear(n_flat, len(H), bias=False)
        with t.no_grad():
            self.skip.weight.copy_(t.as_tensor(W0.T, dtype=t.float32))
        self.embed = t.nn.Linear(n_in, width)
        self.pos = t.nn.Parameter(.02 * t.randn(1, L, width))
        self.gru = encoder == "gru"
        self.enc = (t.nn.GRU(width, width, batch_first=True) if self.gru else
                    t.nn.TransformerEncoderLayer(width, 2, 2 * width, dropout=0., batch_first=True))
        self.country = t.nn.Embedding(len(COUNTRY) + 1, 8, padding_idx=0)
        self.group = t.nn.Embedding(len(GROUPS), 4)
        t.nn.init.zeros_(self.country.weight)
        self.head = t.nn.Linear(width + 12, len(H))
        t.nn.init.zeros_(self.head.weight)
        t.nn.init.zeros_(self.head.bias)

    def forward(self, z, flat, country, group):
        e = self.enc(self.embed(z) + self.pos)
        h = (e[0] if self.gru else e)[:, -1]
        return self.skip(flat) + self.head(t.cat([h, self.country(country), self.group(group)], 1))


def masked_mae(pred, y):
    ok = ~t.isnan(y)
    return (pred[ok] - y[ok]).abs().mean()


def train_net(d, tr, va, stats, encoder, seed, W0, kind, epochs, y_val=None):
    """Train on d["y"][tr]; with `va`, select the earliest best epoch on `y_val` (separate labels)."""
    t.manual_seed(seed)

    def tensors(idx, labels=None):
        z, _ = design(d, idx, stats)
        flat, _ = ridge_features(d, idx, stats, kind)
        if kind == "rates-only":
            z = z[:, :, :1]
        return (t.tensor(z, dtype=t.float32), t.tensor(flat, dtype=t.float32),
                t.tensor(d["country"][idx]), t.tensor(d["group"][idx]),
                t.tensor((d["y"] if labels is None else labels)[idx], dtype=t.float32))
    a = tensors(tr)
    net = Net(a[0].shape[-1], a[1].shape[-1], encoder, W0)
    opt = t.optim.AdamW(net.parameters(), lr=.005, weight_decay=.01)
    b = tensors(va, y_val) if va is not None else None
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        net.train()
        opt.zero_grad()
        y = a[4]
        ok = ~t.isnan(y)
        loss = ((net(*a[:4]) - t.nan_to_num(y)).square() * ok).sum() / ok.sum() + .01 * net.country.weight.square().mean()
        loss.backward()
        opt.step()
        if b is not None:
            net.eval()
            with t.no_grad():
                s_ = masked_mae(net(*b[:4]), b[4]).item()
            if s_ < best:
                best, chosen = s_, ep
    return net, chosen, tensors


def local_linear(d, tr, ev):
    """Per-country direct regression on its own unemployment history and season (own past only)."""
    out = np.full((len(ev), len(H)), np.nan)
    for c in set(d["country"][ev]):
        own = tr[d["country"][tr] == c]
        rows = ev[d["country"][ev] == c]
        if len(own) < 12:
            continue
        stats = fit_stats(d, own)
        F = lambda idx: np.concatenate([np.ones((len(idx), 1)), design(d, idx, stats)[0][:, -4:, 0], d["season"][idx][:, 1:]], 1)
        W = np.zeros((F(own).shape[1], len(H)))
        W[:] = np.nan
        for j in range(len(H)):
            ok = ~np.isnan(d["y"][own, j])
            if ok.sum() < 8:
                continue
            pen = np.sqrt(1e-2 * ok.sum()) * np.diag(np.r_[0, np.ones(F(own).shape[1] - 1)])
            W[:, j] = np.linalg.lstsq(np.vstack([F(own)[ok], pen]), np.r_[d["y"][own][ok, j], np.zeros(len(pen))], rcond=None)[0]
        out[np.searchsorted(ev, rows)] = F(rows) @ W
    return out


def sarima_h1(panel, d, ev):
    """Protocol v04 regression with SARIMA errors on the (P, E, U) triplet, one step ahead only."""
    out = np.full(len(ev), np.nan)
    for i, k in enumerate(ev):
        c, o = d["keys"][k]
        series = {q: (np.array([r["part15"], r["emp15"], r["une15"]]), bool(r["brk"]))
                  for (cc, q), r in panel.items() if cc == c and q <= o and not np.isnan([r["part15"], r["emp15"], r["une15"]]).any()}
        try:
            out[i] = baselines.sarima_regression(series, o + 1, 4, min_length=8)[2] - d["base"][k]
        except (ValueError, KeyError, IndexError):
            pass
    return out


def evaluate(panel, d, year, held=None, encoders=("attention",), kinds=("all inputs", "rates-only")):
    target_q = lambda k, j: d["keys"][k][1] + H[j]
    def before(limit, excl=None):
        return np.array([k for k in range(len(d["y"])) if d["keys"][k][1] + 1 < limit
                         and (excl is None or s.GROUP[d["keys"][k][0]] != excl)])
    def in_year(y_, only=None):
        return np.array([k for k in range(len(d["y"])) if any(4 * y_ <= d["keys"][k][1] + h < 4 * y_ + 4 for h in H)
                         and (only is None or s.GROUP[d["keys"][k][0]] == only)])
    tr, ev = before(4 * year, held), in_year(year, held)
    itr, iva = before(4 * (year - 1), held), in_year(year - 1)
    if not len(ev):
        return []
    # Targets of a sample may straddle the fold boundary: score only horizons dated in the fold year,
    # and train only on horizons dated before it.
    y_tr = d["y"].copy()
    for k in range(len(y_tr)):
        for j in range(len(H)):
            if target_q(k, j) >= 4 * year:
                y_tr[k, j] = np.nan
    y_in = d["y"].copy()
    for k in range(len(y_in)):
        for j in range(len(H)):
            if target_q(k, j) >= 4 * (year - 1):
                y_in[k, j] = np.nan
    rows = []

    def emit(model, seed, pred):
        for i, k in enumerate(ev):
            c, o = d["keys"][k]
            for j, h in enumerate(H):
                q = o + h
                if 4 * year <= q < 4 * year + 4 and not np.isnan(d["y"][k, j]):
                    rows.append(dict(fold=year, held=held or "", model=model, seed=seed, country=c, group=s.GROUP[c],
                                     origin=o, h=h, y=round(float(d["y"][k, j] + d["base"][k]), 4),
                                     pred=round(float(pred[i, j] + d["base"][k]), 4) if not np.isnan(pred[i, j]) else ""))

    zero = np.zeros((len(ev), len(H)))
    emit("persistence", 0, zero)
    seas = np.full((len(ev), len(H)), np.nan)
    for i, k in enumerate(ev):
        c, o = d["keys"][k]
        for j, h in enumerate(H):
            r = panel.get((c, o + h - 4))
            if r is not None and not np.isnan(r["une15"]):
                seas[i, j] = r["une15"] - d["base"][k]
    emit("seasonal naive", 0, seas)
    dd = dict(d, y=y_tr)
    emit("local linear, per country", 0, local_linear(dd, tr, ev))
    h1 = np.full((len(ev), len(H)), np.nan)
    h1[:, 0] = sarima_h1(panel, d, ev)
    emit("SARIMA regression, per country (h=1)", 0, h1)
    for kind in ("rates-only", "all inputs"):
        stats, istats = fit_stats(d, tr), fit_stats(d, itr)
        Fi, nfe = ridge_features(dict(d, y=y_in), itr, istats, kind)
        Fv, _ = ridge_features(d, iva, istats, kind)
        yv = d["y"][iva].copy()
        for i, k in enumerate(iva):
            for j in range(len(H)):
                if not 4 * (year - 1) <= target_q(k, j) < 4 * year:
                    yv[i, j] = np.nan
        yv_full = np.full_like(d["y"], np.nan)
        yv_full[iva] = yv
        lam = min(RIDGE, key=lambda l: np.nanmean(np.abs(Fv @ ridge(Fi, y_in[itr], l, nfe) - yv)))
        F, nfe = ridge_features(d, tr, stats, kind)
        W = ridge(F, y_tr[tr], lam, nfe)
        emit(f"pooled ridge + country effects, {kind}", 0, ridge_features(d, ev, stats, kind)[0] @ W)
        if kind not in kinds:
            continue
        Wi = ridge(Fi, y_in[itr], lam, nfe)
        for enc in encoders:
            for seed in SEEDS:
                _, chosen, _ = train_net(dict(d, y=y_in), itr, iva, istats, enc, seed, Wi, kind, 300, y_val=yv_full)
                net, _, tensors = train_net(dict(d, y=y_tr), tr, None, stats, enc, seed, W, kind, chosen)
                net.eval()
                with t.no_grad():
                    a = tensors(ev)
                    emit(f"network [{enc}], {kind}", seed, net(*a[:4]).numpy().astype(float))
    return rows


def run(out, folds, groupout):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    panel = load()
    d = samples(panel, RATES + STRUCTURE + FLOWS)
    assert all(o + h < CUTOFF or np.isnan(d["y"][i, j]) for i, (_, o) in enumerate(d["keys"]) for j, h in enumerate(H))
    rows = []
    for year in folds:
        if groupout:
            for g in ("Pacific Alliance", "Balkans", "Other Latin America"):
                rows += evaluate(panel, d, year, held=g, kinds=("all inputs",))
        else:
            rows += evaluate(panel, d, year)
        print("fold", year, len(rows), flush=True)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(folds=folds, groupout=groupout, seeds=SEEDS, horizons=H, window=L,
                                                  samples=len(d["y"]), code=code), indent=1) + "\n")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--groupout", action="store_true")
    a.add_argument("--fold", type=int, action="append")
    o = a.parse_args()
    run(o.out, tuple(o.fold or FOLDS), o.groupout)
