"""Is the network (no graph, no Hamiltonian) competitive? Paired MAE differences on common cells.

Network = the hybrid with data-driven seasonal initialization (seasonfix.py arm "init", the default since
2026-12-18); --v0 uses the earlier zero-start network (seasonal.py "network + seasonal + scaled loss"). Errors
are averaged over seeds. Difference = network MAE - baseline
MAE (negative: the network is better), 95% interval by a bootstrap over target quarters (all countries of
a quarter resampled together, since they share shocks), 2000 draws. Also the share of countries where the
network's MAE is lower. The pooled LSTNet (lstnet.py) is a comparator except under --v0. --net NAME DIR scores another network (an arch.py arm). Usage: python3 compete.py [--with-covid] [--v0] [--net NAME DIR]
"""
import csv
import glob
import random
import sys
from collections import defaultdict

V0 = "--v0" in sys.argv
NET, NET_DIR = ("network + seasonal + scaled loss", "seasonal") if V0 else ("init", "seasonfix")
if "--net" in sys.argv:                          # e.g. --net "LSTNet core + highway" arch (arch.py arms)
    i = sys.argv.index("--net")
    NET, NET_DIR = sys.argv[i + 1], sys.argv[i + 2]
BASE = {"persistence": "rolling", "seasonal naive": "rolling", "local linear, per country": "rolling",
        "SARIMA regression, per country (h=1)": "rolling", "pooled ridge": "seasonal",
        "pooled ridge + country seasonal effects": "seasonal", "network": "seasonal"}
if not V0:
    BASE["LSTNet (pooled)"] = "lstnet"          # lstnet.py, added 2026-12-18; --v0 keeps the old table
if "--net" in sys.argv:                          # with another network: the r16 hybrid and the r17 arch at full weight
    for k, v in (("init", "seasonfix"), ("LSTNet core + highway", "arch")):
        if k != NET:
            BASE[k] = v


def load(covid):
    err = defaultdict(list)
    for d in ("rolling", "seasonal", "seasonfix", "lstnet", "arch", "final", "final0"):
        for f in glob.glob(f"Results/{d}/*/predictions.csv"):
            for r in csv.DictReader(open(f)):
                m = r["model"]
                if r["pred"] == "" or (not (m == NET and d == NET_DIR) and BASE.get(m) != d) or (not covid and int(r["fold"]) in (2020, 2021)):
                    continue
                err[(m, r["country"], int(r["origin"]), int(r["h"]))].append(abs(float(r["pred"]) - float(r["y"])))
    return {k: sum(v) / len(v) for k, v in err.items()}


def main(covid):
    e = load(covid)
    rng = random.Random(0)
    print("| baseline | h | n | network - baseline | 95% interval | countries where network is better |")
    print("|---|---|---|---|---|---|")
    for b in BASE:
        for h in (1, 2, 3, 4):
            cells = [(c, o) for (m, c, o, hh) in e if m == b and hh == h and (NET, c, o, h) in e]
            if not cells:
                continue
            byq = defaultdict(list)
            for c, o in cells:
                byq[o + h].append(e[(NET, c, o, h)] - e[(b, c, o, h)])
            qs = list(byq)
            mean = lambda sample: sum(sum(byq[q]) for q in sample) / sum(len(byq[q]) for q in sample)
            boot = sorted(mean([rng.choice(qs) for _ in qs]) for _ in range(2000))
            byc = defaultdict(lambda: [0., 0.])
            for c, o in cells:
                byc[c][0] += e[(NET, c, o, h)]
                byc[c][1] += e[(b, c, o, h)]
            win = sum(a < z for a, z in byc.values())
            print(f"| {b} | {h} | {len(cells)} | {mean(qs):+.3f} | [{boot[50]:+.3f}, {boot[1949]:+.3f}] | {win}/{len(byc)} |")


if __name__ == "__main__":
    main("--with-covid" in sys.argv)
