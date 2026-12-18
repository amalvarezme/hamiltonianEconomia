"""Summary of the seasonal correction (Results/seasonfix) against base and per-country baselines.
MAE by arm and horizon, Latin American countries at h=1 and h=4, paired difference against base and
against SARIMA / local linear with a quarter-cluster bootstrap (2000 draws). Usage: python3 sfsummary.py [--with-covid]
"""
import csv
import glob
import random
import sys
from collections import defaultdict

covid = "--with-covid" in sys.argv
e = defaultdict(list)
for f in glob.glob("Results/seasonfix/*/predictions.csv"):
    for r in csv.DictReader(open(f)):
        if covid or int(r["fold"]) not in (2020, 2021):
            e[(r["model"], r["country"], int(r["origin"]), int(r["h"]))].append(abs(float(r["pred"]) - float(r["y"])))
for f in glob.glob("Results/rolling/*/predictions.csv"):
    for r in csv.DictReader(open(f)):
        if r["model"] in ("SARIMA regression, per country (h=1)", "local linear, per country") and r["pred"] != "" \
                and (covid or int(r["fold"]) not in (2020, 2021)):
            e[(r["model"], r["country"], int(r["origin"]), int(r["h"]))].append(abs(float(r["pred"]) - float(r["y"])))
e = {k: sum(v) / len(v) for k, v in e.items()}
ARMS = ("base", "init", "own lr", "init + own lr")
rng = random.Random(0)


def mae(model, cells):
    v = [e[(model, *c)] for c in cells if (model, *c) in e]
    return sum(v) / len(v) if v else float("nan")


cells = {k[1:] for k in e if k[0] == "base"}
print("| arm | h=1 | h=2 | h=3 | h=4 |\n|---|---|---|---|---|")
for a in ARMS:
    print(f"| {a} | " + " | ".join(f"{mae(a, [c for c in cells if c[2] == h]):.3f}" for h in (1, 2, 3, 4)) + " |")
print("\n| country | h | base | init | own lr | init + own lr | SARIMA | local linear |\n|---|---|---|---|---|---|---|---|")
for c in ("COL", "PER", "MEX", "CHL", "URY", "DOM"):
    for h in (1, 4):
        cc = [x for x in cells if x[0] == c and x[2] == h]
        print(f"| {c} | {h} | " + " | ".join(f"{mae(a, cc):.3f}" for a in ARMS) + " | "
              + " | ".join(f"{mae(b, cc):.3f}" for b in ("SARIMA regression, per country (h=1)", "local linear, per country")) + " |")


def paired(a, b, h, sel=lambda c: True):
    byq = defaultdict(list)
    for (c, o, hh) in cells:
        if hh == h and sel(c) and (a, c, o, h) in e and (b, c, o, h) in e:
            byq[o + h].append(e[(a, c, o, h)] - e[(b, c, o, h)])
    qs = list(byq)
    mean = lambda s: sum(sum(byq[q]) for q in s) / sum(len(byq[q]) for q in s)
    boot = sorted(mean([rng.choice(qs) for _ in qs]) for _ in range(2000))
    return mean(qs), boot[50], boot[1949], sum(len(v) for v in byq.values())


print("\n| comparison | h | scope | difference | 95% interval | n |\n|---|---|---|---|---|---|")
for a in ARMS[1:]:
    for h in (1, 4):
        for scope, sel in (("all", lambda c: True), ("COL+PER", lambda c: c in ("COL", "PER")),
                           ("other countries", lambda c: c not in ("COL", "PER"))):
            d, lo, hi, n = paired(a, "base", h, sel)
            print(f"| {a} - base | {h} | {scope} | {d:+.3f} | [{lo:+.3f}, {hi:+.3f}] | {n} |")
for a in ARMS:
    for b in ("SARIMA regression, per country (h=1)", "local linear, per country"):
        d, lo, hi, n = paired(a, b, 1)
        print(f"| {a} - {b.split(',')[0]} | 1 | all | {d:+.3f} | [{lo:+.3f}, {hi:+.3f}] | {n} |")
