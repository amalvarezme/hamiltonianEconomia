"""Reads the pilot by the rules of DESIGN.md: read.py RUNS select | confirm ARM | board [ARM ...]"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats as st

RUNS, BASE = Path(sys.argv[1]), "psanh"
FAMILIES = ("Persistence", "Seasonal naive", "SARIMA", "Ridge", "Gradient boosting", "LSTNet")


def load(first, last, seeds=3):
    cells, y = defaultdict(lambda: defaultdict(lambda: defaultdict(list))), {}
    for f in sorted(RUNS.glob("*.csv")):
        if first <= int(f.stem[-4:]) <= last:
            for r in csv.DictReader(open(f)):
                k, h, seed = (r["country"], int(r["origin"])), int(r["h"]), int(r["seed"])
                y[(*k, h)] = float(r["y"])
                if seed == 0 or seed <= 800 + seeds:
                    cells[r["model"]][k][h].append(float(r["pred"]))
    P = {a: {k: {h: np.mean(v) for h, v in c.items()} for k, c in by.items()} for a, by in cells.items()}
    mean = lambda a, b: {k: {h: (x + P[b][k][h]) / 2 if h in P[b].get(k, {}) else x for h, x in c.items()} for k, c in P[a].items()}
    if "Ridge" in P:
        P["ridge-blend"] = mean(BASE, "Ridge")
    if "SARIMA" in P:                                              # the arm alone where SARIMA has no forecast
        for a in [a for a in P if a not in ("SARIMA", "Persistence", "Seasonal naive", "ridge-blend")]:
            P[a + "+SARIMA"] = mean(a, "SARIMA")
    return P, y


def errors(P, y, last_target):
    """{view: {model: {(country, origin): error}}}; a path counts when its four targets are observed by `last_target`."""
    one, path = {}, {}
    for a, by in P.items():
        one[a] = {k: abs(p[1] - y[(*k, 1)]) for k, p in by.items() if 1 in p and k[1] + 1 <= last_target}
        path[a] = {k: np.mean([abs(p[h] - y[(*k, h)]) for h in p]) for k, p in by.items() if len(p) == 4 and k[1] + 4 <= last_target}
    return dict(one=one, path=path)


def paired(a, b):
    ks = sorted(set(a) & set(b))
    by = defaultdict(list)
    for k in ks:
        by[k[0]].append(a[k] - b[k])
    s, n = np.array([sum(v) for v in by.values()]), np.array([len(v) for v in by.values()])
    draw = np.random.default_rng(0).integers(0, len(s), (2000, len(s)))
    lo, hi = np.quantile(s[draw].sum(1) / n[draw].sum(1), [.025, .975])
    v = s / n
    return dict(n=len(ks), a=np.mean([a[k] for k in ks]), b=np.mean([b[k] for k in ks]), lo=lo, hi=hi,
                p=st.wilcoxon(v).pvalue if np.any(v) else 1., better=int((v < 0).sum()), of=len(v))


def show(E, arms, base=BASE):
    for a in arms:
        out = []
        for v in ("path", "one"):
            r = paired(E[v][a], E[v][base])
            out.append(f"{v} {r['a']:.4f} vs {r['b']:.4f} ({100 * (r['a'] / r['b'] - 1):+.1f}%) [{r['lo']:+.3f},{r['hi']:+.3f}] "
                       f"p {r['p']:.3f} better {r['better']}/{r['of']} n {r['n']}")
        print(f"{a:28s}", " | ".join(out))


mode, args = sys.argv[2], sys.argv[3:]
if mode == "select":
    E = errors(*load(2012, 2018), 4 * 2018 + 3)
    show(E, sorted((a for a in E["path"] if a != BASE), key=lambda a: np.mean(list(E["path"][a].values()))))
elif mode == "confirm":
    E = errors(*load(2019, 2022), 4 * 2022 + 3)
    show(E, args)
    print("--- the choice against every comparator and control")
    show(E, args, base="SARIMA")
    for c in ("Ridge", "Gradient boosting", "LSTNet", "LSTNet+SARIMA", "Ridge+SARIMA", "Gradient boosting+SARIMA", "psanh+SARIMA"):
        print(f"[{c}]", end=" ")
        show(E, args, base=c)
elif mode == "board":
    for first, last in ((2012, 2022), (2019, 2022)):
        for seeds in (3,):
            E = errors(*load(first, last, seeds), 4 * last + 3)
            names = [a for a in (*FAMILIES, "psanh+SARIMA", "LSTNet+SARIMA", "Ridge+SARIMA", "Gradient boosting+SARIMA", *args) if a in E["path"]]
            print(f"--- folds {first} to {last}, {seeds} seeds; PSANH path {np.mean(list(E['path'][BASE].values())):.4f}, "
                  f"one {np.mean(list(E['one'][BASE].values())):.4f}")
            show(E, names)
