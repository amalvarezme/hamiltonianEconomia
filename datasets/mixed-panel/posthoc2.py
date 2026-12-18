"""Graph- and Hamiltonian-guided post-hoc readings of the trained mixed network (development folds only).

Retrains posthoc.py's base network per fold (same seeds and selection; predictions identical) and stores,
seed-averaged, for every evaluated (country, origin):
- identity swaps: the forecast when the country index is replaced by each donor country (0 = unknown),
  everything else unchanged -> pred_swap [donors, n, horizons]. Read as a transferability graph.
- exact pairwise Shapley interaction indices between the 9 input groups -> inter [n, 9, 9, horizons].
- stock-flow ordered (asymmetric) Shapley values: permutations restricted to the tiers
  structure (country identity, regime flags, education composition) -> labour-market flows -> stocks
  (the remaining rate groups), and the reverse order of the last two tiers -> asym_flows_first,
  asym_stocks_first [n, 9, horizons]. Both satisfy efficiency.
Usage: <venv python> posthoc2.py OUT --fold Y
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
import torch as t

import mixed as m
import posthoc as ph
import seasonal as sz

NG = len(ph.NAMES)
IDX = {n: i for i, n in enumerate(ph.NAMES)}
STRUCTURE = [IDX["country identity"], IDX["regime flags (break, COVID)"], IDX["education composition"]]
FLOWS = [IDX["labour-market flows"]]
STOCKS = [i for i in range(NG) if i not in STRUCTURE + FLOWS]


def interactions(v):
    """Shapley interaction index I_ij for every pair: [n, 9, 9, H]."""
    n, H = v[()].shape
    out = np.zeros((n, NG, NG, H))
    for i, j in itertools.combinations(range(NG), 2):
        rest = [k for k in range(NG) if k not in (i, j)]
        acc = 0.
        for r in range(NG - 1):
            w = math.factorial(r) * math.factorial(NG - r - 2) / math.factorial(NG - 1)
            for S in itertools.combinations(rest, r):
                key = lambda extra: tuple(sorted(S + extra))
                acc = acc + w * (v[key((i, j))] - v[key((i,))] - v[key((j,))] + v[key(())])
        out[:, i, j] = out[:, j, i] = acc
    return out


def ordered(v, tiers):
    """Shapley values over permutations that respect the tier order (uniform within a tier)."""
    n, H = v[()].shape
    phi = np.zeros((n, NG, H))
    before = []
    for tier in tiers:
        for i in tier:
            peers = [k for k in tier if k != i]
            for r in range(len(peers) + 1):
                w = math.factorial(r) * math.factorial(len(tier) - r - 1) / math.factorial(len(tier))
                for T in itertools.combinations(peers, r):
                    base = tuple(sorted(before + list(T)))
                    phi[:, i] += w * (v[tuple(sorted(base + (i,)))] - v[base])
        before += tier
    return phi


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
    acc = dict(pred=0., pred_swap=0., inter=0., asym_flows_first=0., asym_stocks_first=0., shapley=0.)
    for seed in m.SEEDS:
        _, chosen = ph.fit(d, itr, y_in, iva, y_iv, istats, seed, Wi, 300, None)
        net, _ = ph.fit(d, tr, y_tr, None, None, stats, seed, W, chosen, None)
        net.eval()
        swaps = []
        for donor in range(len(m.COUNTRY) + 1):
            country = d["country"].copy()
            country[ev] = donor
            with t.no_grad():
                swaps.append(net.forward_all(*ph.tensors(d, ev, stats, d["y"], country=country)[:7]).numpy())
        v = {S: ph.coalition_value(net, d, ev, stats, set(S)) for r in range(NG + 1)
             for S in itertools.combinations(range(NG), r)}
        full = v[tuple(range(NG))]
        a_ff = ordered(v, [STRUCTURE, FLOWS, STOCKS])
        a_sf = ordered(v, [STRUCTURE, STOCKS, FLOWS])
        sym = ordered(v, [list(range(NG))])
        for a in (a_ff, a_sf, sym):
            assert np.allclose(a.sum(1), full - v[()], atol=1e-4)
        for k, val in dict(pred=full, pred_swap=np.array(swaps), inter=interactions(v),
                           asym_flows_first=a_ff, asym_stocks_first=a_sf, shapley=sym).items():
            acc[k] = acc[k] + val / len(m.SEEDS)
    keys = np.array([f"{d['keys'][k][0]}|{d['keys'][k][1]}" for k in ev])
    return dict(keys=keys, y=y_ev[ev], base=d["base"][ev], **acc)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--fold", type=int, required=True)
    o = a.parse_args()
    out = Path(o.out)
    if out.exists():
        raise FileExistsError(out)
    d = sz.prepare()
    res = evaluate(d, o.fold)
    out.mkdir(parents=True)
    order = [c for c, _ in sorted(m.COUNTRY.items(), key=lambda kv: kv[1])]
    np.savez_compressed(out / "posthoc2.npz", groups=np.array(ph.NAMES), donors=np.array(["unknown"] + order),
                        **{k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype == float else v) for k, v in res.items()})
    code = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(m.HERE).glob("*.py"))}
    (out / "run.json").write_text(json.dumps(dict(fold=o.fold, tiers=dict(structure=STRUCTURE, flows=FLOWS, stocks=STOCKS),
                                                  code=code), indent=1) + "\n")
