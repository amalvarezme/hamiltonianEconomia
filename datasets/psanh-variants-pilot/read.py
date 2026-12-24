"""Reads the pilot by the rules of DESIGN.md: read.py RUNS check | select | confirm ARM | ladder"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats as st

RUNS, STORED = Path(sys.argv[1]), Path(__file__).resolve().parents[1] / "mixed-panel" / "Results"


def load(files, names=None):
    cells, y = defaultdict(lambda: defaultdict(list)), {}
    for f in files:
        for r in csv.DictReader(open(f)):
            if names is None or r["model"] in names:
                k = (r["country"], int(r["origin"]), int(r["h"]))
                cells[r["model"]][k].append(float(r["pred"]))
                y[k] = float(r["y"])
    return {a: {k: abs(np.mean(v) - y[k]) for k, v in c.items()} for a, c in cells.items()}, cells


def measures(e, keys):
    by = [np.mean([e[k] for k in keys if k[2] == h]) for h in (1, 2, 3, 4)]
    return by[0], float(np.mean(by)), by


def boot(diff, keys, unit):
    """95% interval of the mean difference and of its four-horizon mean, resampling `unit` (0 economy, 1 target quarter)."""
    label = [k[0] if unit == 0 else k[1] + k[2] for k in keys]
    ids = sorted(set(label))
    s, n = np.zeros((len(ids), 4)), np.zeros((len(ids), 4))
    pos = {u: i for i, u in enumerate(ids)}
    for k, u, x in zip(keys, label, diff):
        s[pos[u], k[2] - 1] += x
        n[pos[u], k[2] - 1] += 1
    rng = np.random.default_rng(0)
    draw = rng.integers(0, len(ids), (2000, len(ids)))
    m = s[draw].sum(1) / n[draw].sum(1)
    return np.quantile(m[:, 0], [.025, .975]).round(3).tolist(), np.quantile(m.mean(1), [.025, .975]).round(3).tolist()


def wilcoxon(diff, keys, h=None):
    by = defaultdict(list)
    for k, x in zip(keys, diff):
        if h is None or k[2] == h:
            by[k[0]].append(x)
    v = np.array([np.mean(x) for x in by.values()])
    return st.wilcoxon(v).pvalue, int((v < 0).sum()), len(v)


def files(first, last, arms=None):
    return [f for f in sorted(RUNS.glob("*.csv")) if first <= int(f.stem[-4:]) <= last and (arms is None or f.stem[:-5] in arms)]


def report(e, base, arms, skip=()):
    keys = sorted(set.intersection(*[set(e[a]) for a in arms + [base]]))
    keys = [k for k in keys if (k[1] + k[2]) // 4 not in skip]
    b1, b4, _ = measures(e[base], keys)
    print(f"cells {len(keys)}; {base}: one quarter {b1:.3f}, four-horizon mean {b4:.3f}")
    for a in arms:
        if a == base:
            continue
        a1, a4, by = measures(e[a], keys)
        d = [e[a][k] - e[base][k] for k in keys]
        ce, qe = boot(d, keys, 0), boot(d, keys, 1)
        w1, wa = wilcoxon(d, keys, 1), wilcoxon(d, keys)
        print(f"{a:26s} h1 {a1:.3f} ({a1 - b1:+.3f}, econ {ce[0]}, qtr {qe[0]}, Wilcoxon {w1[0]:.3f} better {w1[1]}/{w1[2]}) | mean {a4:.3f} "
              f"({a4 - b4:+.3f}, econ {ce[1]}, qtr {qe[1]}, Wilcoxon {wa[0]:.3f} better {wa[1]}) | score {50 * (a1 / b1 + a4 / b4 - 2):+.2f}% "
              f"{'CANDIDATE' if a1 < b1 and a4 < b4 else ''} by h {np.round(by, 3).tolist()}")


mode = sys.argv[2]
if mode == "check":
    _, ours = load(files(2012, 2022, {"psanh"}))
    _, old = load([STORED / "final" / str(y) / "predictions.csv" for y in range(2012, 2023)], {"final"})
    same = [k for k in ours["psanh"] if k in old["final"]]
    print("cells", len(same), "largest deviation", max(np.abs(np.array(ours["psanh"][k]) - np.array(old["final"][k])).max() for k in same))
elif mode == "select":
    e, _ = load(files(2012, 2018))
    report(e, "psanh", [a for a in e if not a.startswith("lstnet")])
elif mode == "confirm":
    e, _ = load(files(2019, 2022, {"psanh", sys.argv[3]}))
    report(e, "psanh", [sys.argv[3]])
else:
    e, _ = load(files(2012, 2022, {"psanh", "lstnet+country", "lstnet+country+weight", "lstnet+country-live"}))
    old, _ = load([STORED / "lstnet" / str(y) / "predictions.csv" for y in range(2012, 2023)])
    full, _ = load([STORED / "arch" / str(y) / "predictions.csv" for y in range(2012, 2023)], {"LSTNet core + highway"})
    e.update({"lstnet": old["LSTNet (pooled)"], "psanh without weight": full["LSTNet core + highway"]})
    for skip in ((), (2020, 2021)):
        print("\nwithout", skip or "nothing")
        report(e, "psanh", ["lstnet", "lstnet+country", "lstnet+country-live", "lstnet+country+weight", "psanh without weight"], skip)
    print("\nsteps: the group embedding (file name lstnet+country), then the country embedding that trains")
    report(e, "lstnet", ["lstnet+country", "lstnet+country-live"])
    report(e, "lstnet+country", ["lstnet+country-live"])
