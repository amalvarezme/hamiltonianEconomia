"""Contrasts of DESIGN.md on common cells, with the stored predictions and bootstraps of datasets/mixed-panel.

Errors and intervals come from paired.py (absolute error per cell, averaged over the hybrid's three seeds;
2,000 draws over target quarters and over economies). Common cells: every model has a forecast. SARIMA exists
at one quarter only. Usage: <venv python> compare.py RUN   (prints Markdown; no target of 2023 or later)
"""
import csv
import glob
import sys
from collections import defaultdict

import numpy as np

import data
import flow
from paired import COVID, HEAD, contrast, errors

FLOW, LINKED = flow.NAMES["solved"], flow.NAMES["linked"]
HYBRID, SARIMA, LOCAL, PERSIST = "hybrid", "SARIMA", "local linear", "persistence"
STORED = {HYBRID: ("final", "final"), SARIMA: ("rolling", "SARIMA regression, per country (h=1)"),
          LOCAL: ("rolling", "local linear, per country"), PERSIST: ("rolling", "persistence")}


def targets(pattern):
    out = {}
    for f in glob.glob(pattern):
        with open(f) as fh:
            for r in csv.DictReader(fh):
                o, h = int(r["origin"]), int(r["h"])
                assert data.check_target(o + h) // 4 == int(r["fold"])
                out[r["country"], o, h] = float(r["y"])
    return out


def load(run):
    paths = {FLOW: (f"{run}/*/predictions.csv", FLOW), LINKED: (f"{run}/*/predictions.csv", LINKED)}
    paths |= {k: (str(data.MIXED / f"Results/{d}/*/predictions.csv"), m) for k, (d, m) in STORED.items()}
    ys = [targets(p) for p in sorted({p for p, _ in paths.values()})]
    for a in ys:
        assert all(abs(a[k] - ys[0][k]) < 1e-3 for k in a.keys() & ys[0].keys()), "targets differ between files"
    e = {k: errors(*v) for k, v in paths.items()}
    keep = {}
    for h in data.H:
        need = [m for m in e if m != SARIMA or h == 1]
        keep[h] = set.intersection(*({k for k in e[m] if k[2] == h} for m in need))
    listed = {k for k in ys[-1]}
    return {m: {k: v for k, v in d.items() if k in keep[k[2]]} for m, d in e.items()}, keep, listed


def table(e, by, title, h=None):
    """MAE per group of cells (`by` maps a cell to its row), one line per row and horizon."""
    print(f"\n### {title}\n\n| | h | n | " + " | ".join(e) + " |\n|" + "---|" * (len(e) + 3))
    cells = defaultdict(list)
    for k in e[FLOW]:
        if h is None or k[2] in h:
            cells[by(k), k[2]].append(k)
    for (row, hh), ks in sorted(cells.items()):
        vals = [f"{np.mean([d[k] for k in ks]):.3f}" if ks[0] in d else "" for d in e.values()]
        print(f"| {row} | {hh} | {len(ks)} | " + " | ".join(vals) + " |")


def main(run):
    e, keep, _ = load(run)
    fold = lambda k: (k[1] + k[2]) // 4
    parts = {"without folds 2020-21": lambda k: fold(k) not in COVID, "folds 2020-21": lambda k: fold(k) in COVID}
    print("common cells by horizon:", {h: len(v) for h, v in keep.items()}, "economies:", len({k[0] for v in keep.values() for k in v}))
    for name, inside in parts.items():
        part = {m: {k: v for k, v in d.items() if inside(k)} for m, d in e.items()}
        table(part, lambda k: "all", f"MAE (pp), {name}")
        print(f"\n### Paired differences, {name} (negative: the first model has the smaller error)\n\n{HEAD}")
        for m in (HYBRID, SARIMA, LOCAL, PERSIST):
            for h in data.H:
                contrast(part[m], part[FLOW], f"{m} - {FLOW}", h)
        for h in data.H:
            contrast(part[FLOW], part[LINKED], f"{FLOW} - {LINKED}", h)
    table(e, fold, "MAE by fold")
    table({m: {k: v for k, v in d.items() if parts["without folds 2020-21"](k)} for m, d in e.items()}, lambda k: k[0],
          "MAE by economy, without folds 2020-21")
    table({m: {k: v for k, v in d.items() if parts["folds 2020-21"](k)} for m, d in e.items()}, lambda k: k[0],
          "MAE by economy, folds 2020-21")


if __name__ == "__main__":
    main(sys.argv[1])
