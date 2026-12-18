"""Development-only exploration: can the whole forecast live inside one pooled network?

Rolling origin (primary): for each validation year Y in 2017..2022, every model is
trained on targets before Y. Hyperparameters (ridge penalty, neural epoch count)
are chosen on an inner split (train before Y-1, validate on Y-1) and the model is
refit on all targets before Y. Leave-country-out (secondary): the same, but the
evaluated country contributes no training target; its own past still enters its
input window, as it would for a new economy.

Targets from 2023 onward are never built: `keys()` refuses them. Releases are
scored as full tables (one row per window); training uses the v4 "fit" mode
(complete table plus one cycling publication template).
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch as t

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "implementations/unemployment-forecast/src"
sys.path.insert(0, str(SRC))

from Unemployment_Forecast import baselines, joint, releases  # noqa: E402
from Unemployment_Forecast_Benchmark import experiments  # noqa: E402
from Unemployment_Forecast_Full import linked, strata  # noqa: E402

t.set_default_dtype(t.float64)
CUTOFF = 2023 * 4                      # first test quarter; never built
FOLDS = tuple(range(2017, 2023))
SEEDS = (801, 802, 803)
GROUPS = {"Nordic": "FIN NOR SWE", "West": "AUT BEL CHE DEU NLD", "South": "CYP GRC ITA PRT TUR",
          "Central-East": "CZE HUN LTU POL ROU SVN", "Balkan": "SRB"}
GROUP_OF = {c: g for g, cs in GROUPS.items() for c in cs.split()}
RIDGE = (0., 1e-4, 1e-3, 1e-2, 1e-1, 1.)
MAX_EPOCHS = 300
FE_PENALTY = joint.COUNTRY_PENALTY


def keys(clean, before=CUTOFF):
    """Peer windows (country, q) with complete tables at q-4..q-1 and q, strictly before `before`."""
    if before > CUTOFF:
        raise ValueError("test targets are out of scope")
    out = []
    for c, q in sorted(clean):
        if c in releases.PEERS and q < before and all((c, q - k) in clean for k in range(1, 5)):
            out.append((c, q))
    return out


def split(ks, year, held=None):
    """Training keys before `year` (without `held`) and evaluation keys in `year` (only `held` if given)."""
    train = [k for k in ks if k[1] < 4 * year and k[0] != held]
    test = [k for k in ks if 4 * year <= k[1] < 4 * (year + 1) and (held is None or k[0] == held)]
    return train, test


class Data:
    def __init__(self):
        self.ctx = linked.setup()
        self.clean, self.partial = self.ctx["clean"], self.ctx["partial"]
        self.cache = {}

    def batch(self, ks, mode, beta):
        """v4 batch with the observable design, decoded anchor at `beta`, and country indices."""
        self.ctx["beta"] = beta
        d, old = linked._aligned(self.ctx, ks, mode, self.ctx["band"])
        d.update(design=old["design"], ref=old["ref"], u=d["y"][:, 2],
                 cid=t.tensor([joint.IDS.get(k[0], 0) for k in d["keys"]]))
        return d

    def ols(self, ks):
        old = baselines.build(self.clean, self.partial, ks, self.ctx["masks"], "fit", band=self.ctx["band"])
        baselines.anchor(old, old["y"])
        return old["beta"]


def ridge_fe(tr, lam):
    """Pooled design plus country fixed effects; the penalty shrinks only the country effects."""
    n = len(tr["u"])
    onehot = t.nn.functional.one_hot(tr["cid"], len(joint.IDS) + 1).to(t.float64)
    X = t.cat([tr["design"], onehot], 1)
    P = t.zeros(X.shape[1], X.shape[1])
    P[tr["design"].shape[1]:, tr["design"].shape[1]:] = t.eye(onehot.shape[1])
    A = t.cat([X, (lam * n) ** .5 * P[tr["design"].shape[1]:]]) if lam else X
    b = t.cat([tr["u"] - tr["ref"][:, 2], t.zeros(onehot.shape[1])]) if lam else tr["u"] - tr["ref"][:, 2]
    return t.linalg.lstsq(A, b, driver="gelsd").solution


def ridge_predict(d, w):
    onehot = t.nn.functional.one_hot(d["cid"], len(joint.IDS) + 1).to(t.float64)
    return d["ref"][:, 2] + t.cat([d["design"], onehot], 1) @ w


class OneNet(t.nn.Module):
    """Level head (pooled linear design + shrunk country level + optional deep term) plus the certified correction."""

    def __init__(self, encoder, beta_u, level, deep, warm):
        super().__init__()
        self.net = joint.Head(encoder, "joint")
        self.level_free = level
        self.w = t.nn.Parameter(beta_u.clone() if warm else t.zeros_like(beta_u), requires_grad=level)
        self.fe = t.nn.Embedding(len(joint.IDS) + 1, 1, padding_idx=0)
        t.nn.init.zeros_(self.fe.weight)
        self.g = t.nn.Linear(8, 1) if deep else None
        if self.g is not None:
            t.nn.init.zeros_(self.g.weight)
            t.nn.init.zeros_(self.g.bias)

    def forward(self, d):
        u = d["ref"][:, 2] + d["design"] @ self.w
        if self.level_free:
            u = u + self.fe(d["cid"])[:, 0]
        if self.g is not None:
            n = self.net
            enc = n.encoder(n.embed(d["x"]) + n.position[:, -3:])
            u = u + self.g((enc[0] if n.gru else enc)[:, -1])[:, 0][d["index"]]
        lo, hi = self.net(d)
        return u, joint.decision(d, lo, hi), lo, hi

    def penalty(self):
        return FE_PENALTY * self.fe.weight.square().mean() if self.level_free else 0.


ARMS = {"v4 (OLS + certified c)": dict(level=False, deep=False, warm=True, epochs=24),
        "one-net linear level": dict(level=True, deep=False, warm=True, epochs=MAX_EPOCHS),
        "one-net deep level": dict(level=True, deep=True, warm=True, epochs=MAX_EPOCHS),
        "one-net deep level, cold start": dict(level=True, deep=True, warm=False, epochs=MAX_EPOCHS)}


def train(arm, encoder, seed, tr, beta_u, epochs, val=None):
    """Full-batch Eq. 7 training; with `val`, return the earliest best epoch on validation U MAE."""
    t.manual_seed(seed)
    m = OneNet(encoder, beta_u, ARMS[arm]["level"], ARMS[arm]["deep"], ARMS[arm]["warm"])
    params = [p for p in m.parameters() if p.requires_grad]
    opt = joint.matched_optimizer(params)
    best, chosen = np.inf, epochs
    for ep in range(1, epochs + 1):
        m.train()
        opt.zero_grad()
        u, c, lo, hi = m(tr)
        loss = joint.structural_loss(u - tr["u"], c, lo, hi, m.net.deviation.weight, joint.WORST_WEIGHT)
        (loss + m.penalty()).backward()
        opt.step()
        if val is not None:
            m.eval()
            with t.no_grad():
                uv, cv, *_ = m(val)
                s = (uv + cv - val["u"]).abs().mean().item()
            if s < best:
                best, chosen = s, ep
    return m, chosen


def predict(m, d):
    m.eval()
    with t.no_grad():
        u, c, *_ = m(d)
    return (u + c).numpy(), (c != 0).numpy()


def sarima(data, ks):
    """Per-country dynamic regression with SARIMA errors, fitted on the origin prefix only (protocol v04)."""
    out = np.full(len(ks), np.nan)
    for i, (c, q) in enumerate(ks):
        hist = {(cc, k): v for (cc, k), v in data.clean.items() if cc == c and k < q}
        series = experiments._linked_series(hist, c)
        try:
            out[i] = baselines.sarima_regression(series, q, 4, min_length=strata.MIN_SEGMENT)[2]
        except (ValueError, KeyError):
            pass
    return out


def evaluate(data, ks, year, held=None, encoders=("gru", "attention")):
    """Predictions of every model for the evaluation keys of one fold; rows keyed by (model, seed)."""
    tr_k, ev_k = split(ks, year, held)
    if not ev_k:
        return []
    inner = max(q // 4 for _, q in tr_k)        # latest training year with windows selects
    in_k, iv_k = split(tr_k, inner)
    beta, beta_in = data.ols(tr_k), data.ols(in_k)
    tr, ev = data.batch(tr_k, "fit", beta), data.batch(ev_k, "full", beta)
    itr, iva = data.batch(in_k, "fit", beta_in), data.batch(iv_k, "full", beta_in)
    rows = []

    def emit(model, seed, pred, certified=None):
        for i, k in enumerate(ev["keys"]):
            rows.append(dict(fold=year, held=held or "", model=model, seed=seed, country=k[0], q=k[1],
                             group=GROUP_OF[k[0]], y=float(ev["u"][i]), pred=float(pred[i]),
                             certified=int(certified[i]) if certified is not None else ""))

    emit("persistence (U at q-1)", 0, releases.linked_rates(t.as_tensor(ev["actual"]))[:, 2].numpy())
    emit("seasonal naive (U at q-4)", 0, np.array([float(releases.linked_rates(
        t.as_tensor(data.clean[c, q - 4]))[2]) for c, q in ev["keys"]]))
    emit("SARIMA regression, per country", 0, sarima(data, ev["keys"]))
    with t.no_grad():
        emit("pooled OLS", 0, (ev["ref"][:, 2] + ev["design"] @ beta[:, 2]).numpy())
        lam = min(RIDGE, key=lambda l: (ridge_predict(iva, ridge_fe(itr, l)) - iva["u"]).abs().mean().item())
        emit("pooled OLS + country effects", 0, ridge_predict(ev, ridge_fe(tr, lam)).numpy())
    for enc in encoders:
        for arm, spec in ARMS.items():
            for seed in SEEDS:
                _, chosen = train(arm, enc, seed, itr, beta_in[:, 2], spec["epochs"], iva)
                m, _ = train(arm, enc, seed, tr, beta[:, 2], chosen)
                emit(f"{arm} [{enc}]", seed, *predict(m, ev))
    return rows


def run(out, loco=False, folds=FOLDS, encoders=("gru", "attention")):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    data = Data()
    ks = keys(data.clean)
    rows = []
    for year in folds:
        if loco:
            for c in sorted(releases.PEERS):
                rows += evaluate(data, ks, year, held=c, encoders=encoders)
        else:
            rows += evaluate(data, ks, year, encoders=encoders)
        print("fold", year, "rows", len(rows), flush=True)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(loco=loco, folds=folds, encoders=encoders, arms=list(ARMS), seeds=SEEDS, cutoff=CUTOFF,
                                                  windows=len(ks), code=code), indent=1) + "\n")
    return rows


if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--loco", action="store_true")
    a.add_argument("--fold", type=int, action="append")
    a.add_argument("--encoder", action="append")
    a.add_argument("--arm", action="append", help="restrict neural arms (exact names)")
    o = a.parse_args()
    if o.arm:
        ARMS = {k: v for k, v in ARMS.items() if k in o.arm}
    run(o.out, o.loco, tuple(o.fold or FOLDS), tuple(o.encoder or ("gru", "attention")))
