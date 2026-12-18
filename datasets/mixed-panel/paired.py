"""Paired absolute-error contrasts shared by the summaries (finalsummary.py, checks.py).

errors(): absolute error per (country, origin, horizon) cell, averaged over seeds. contrast(): mean paired
difference on common cells with 95% intervals from 2,000 bootstrap draws over target quarters and,
separately, over economies; each contrast draws from its own generator seeded at 0.
"""
import csv
import glob
import random
from collections import defaultdict

COVID = (2020, 2021)


def errors(pattern, model, folds=None, drop_covid=False):
    e = defaultdict(list)
    for f in glob.glob(pattern):
        for r in csv.DictReader(open(f)):
            if r["model"] != model or r["pred"] == "":
                continue
            Y = int(r["fold"])
            if (folds and Y not in folds) or (drop_covid and Y in COVID):
                continue
            e[(r["country"], int(r["origin"]), int(r["h"]))].append(abs(float(r["pred"]) - float(r["y"])))
    return {k: sum(v) / len(v) for k, v in e.items()}


def draws(cells, unit, seed=0):
    """The 2,000 sorted bootstrap means of the paired differences, resampling whole units."""
    rng = random.Random(seed)              # one stream per contrast: intervals do not depend on call order
    by = defaultdict(list)
    for k, v in cells:
        by[unit(k)].append(v)
    units = list(by)
    mean = lambda s: sum(sum(by[u]) for u in s) / sum(len(by[u]) for u in s)
    return sorted(mean([rng.choice(units) for _ in units]) for _ in range(2000))


def boot(cells, unit, seed=0):
    d = draws(cells, unit, seed)
    return d[50], d[1949]


def upper(cells, unit, seed=0):
    """One-sided upper 95% bound (protocol v05): the 95th percentile of the same 2,000 draws."""
    return draws(cells, unit, seed)[1899]


def contrast(a, b, label, h):
    cells = [((c, o), a[(c, o, hh)] - b[(c, o, hh)]) for (c, o, hh) in a if hh == h and (c, o, hh) in b]
    if not cells:
        return
    q = boot(cells, lambda k: k[1] + h)
    cb = boot(cells, lambda k: k[0])
    mean = sum(v for _, v in cells) / len(cells)
    print(f"| {label} | {h} | {len(cells)} | {mean:+.3f} | [{q[0]:+.3f}, {q[1]:+.3f}] | [{cb[0]:+.3f}, {cb[1]:+.3f}] |")


HEAD = "| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |\n|---|---|---|---|---|---|"
