"""Summarize the architecture factorial (arch.py) with the plain LSTNet (lstnet.py) as reference.

Development folds 2012-2022; main tables exclude folds 2020 and 2021. Errors are absolute errors averaged
over the three seeds per cell, like compete.py. Paired differences are arm minus the current hybrid
("attention + ridge") on common cells, with 95% intervals from 2,000 bootstrap draws over target
quarters and, separately, over economies. Writes Markdown to stdout.
Usage: python3 archsummary.py [--with-covid]
"""
import csv
import glob
import random
import sys
from collections import defaultdict

BASE = "attention + ridge"
ARMS = ("attention + ridge", "LSTNet core + ridge", "attention + highway", "LSTNet core + highway", "LSTNet (pooled)")
SOURCES = {"arch": ARMS[:4], "lstnet": ARMS[4:]}
GROUPS = ("Europe", "Balkans", "Pacific Alliance", "Other Latin America")


def load(covid):
    err, grp = defaultdict(list), {}
    for d, arms in SOURCES.items():
        for f in glob.glob(f"Results/{d}/*/predictions.csv"):
            for r in csv.DictReader(open(f)):
                if r["model"] not in arms or (not covid and int(r["fold"]) in (2020, 2021)):
                    continue
                k = (r["model"], r["country"], int(r["origin"]), int(r["h"]))
                err[k].append(abs(float(r["pred"]) - float(r["y"])))
                grp[r["country"]] = r["group"]
    return {k: sum(v) / len(v) for k, v in err.items()}, grp


def boot(cells, unit, rng):
    by = defaultdict(list)
    for key, v in cells:
        by[unit(key)].append(v)
    units = list(by)
    mean = lambda s: sum(sum(by[u]) for u in s) / sum(len(by[u]) for u in s)
    draws = sorted(mean([rng.choice(units) for _ in units]) for _ in range(2000))
    return draws[50], draws[1949]


def main(covid):
    e, grp = load(covid)
    rng = random.Random(0)
    print(f"# Architecture factorial ({'with' if covid else 'without'} 2020-2021 folds)\n")
    print("Mean absolute error (percentage points), errors averaged over seeds per cell.\n")
    print("| arm | h1 | h2 | h3 | h4 |")
    print("|---|---|---|---|---|")
    for a in ARMS:
        cols = []
        for h in (1, 2, 3, 4):
            v = [x for (m_, c, o, hh), x in e.items() if m_ == a and hh == h]
            cols.append(f"{sum(v) / len(v):.3f}" if v else "-")
        print(f"| {a} | " + " | ".join(cols) + " |")
    print(f"\nPaired difference, arm minus `{BASE}` (negative: the arm is better).\n")
    print("| arm | h | n | difference | 95% quarter bootstrap | 95% country bootstrap | economies where arm is better |")
    print("|---|---|---|---|---|---|---|")
    for a in ARMS[1:]:
        for h in (1, 2, 3, 4):
            cells = [((c, o), e[(a, c, o, h)] - e[(BASE, c, o, h)]) for (m_, c, o, hh) in e
                     if m_ == a and hh == h and (BASE, c, o, h) in e]
            if not cells:
                continue
            mean = sum(v for _, v in cells) / len(cells)
            q = boot(cells, lambda k: k[1] + h, rng)
            cb = boot(cells, lambda k: k[0], rng)
            byc = defaultdict(list)
            for (c, _), v in cells:
                byc[c].append(v)
            win = sum(sum(v) < 0 for v in byc.values())
            print(f"| {a} | {h} | {len(cells)} | {mean:+.3f} | [{q[0]:+.3f}, {q[1]:+.3f}] | [{cb[0]:+.3f}, {cb[1]:+.3f}] | {win}/{len(byc)} |")
    print(f"\nBy group: mean absolute error at one and four quarters.\n")
    print("| arm | " + " | ".join(f"{g} h1 | {g} h4" for g in GROUPS) + " |")
    print("|---|" + "---|" * (2 * len(GROUPS)))
    for a in ARMS:
        cols = []
        for g in GROUPS:
            for h in (1, 4):
                v = [x for (m_, c, o, hh), x in e.items() if m_ == a and hh == h and grp[c] == g]
                cols.append(f"{sum(v) / len(v):.3f}" if v else "-")
        print(f"| {a} | " + " | ".join(cols) + " |")


if __name__ == "__main__":
    main("--with-covid" in sys.argv)
