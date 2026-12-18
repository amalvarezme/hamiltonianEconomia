"""Summary of Results/covid: MAE by arm, fold and horizon; paired difference against "include" on the
clean fold 2022 (bootstrap over countries, since one year has only four target quarters). Usage: python3 covidsummary.py"""
import csv
import glob
import random
from collections import defaultdict

e = defaultdict(list)
for f in glob.glob("Results/covid/*/predictions.csv"):
    for r in csv.DictReader(open(f)):
        e[(r["model"], int(r["fold"]), r["country"], r["group"], int(r["origin"]), int(r["h"]))].append(abs(float(r["pred"]) - float(r["y"])))
e = {k: sum(v) / len(v) for k, v in e.items()}
ARMS = ("include", "exclude flagged", "exclude 2020-21", "downweight")
mae = lambda arm, sel: (lambda v: sum(v) / len(v))([x for k, x in e.items() if k[0] == arm and sel(k)])
for fold in (2021, 2022):
    print(f"\nfold {fold}\n| arm | h=1 | h=2 | h=3 | h=4 | Europe | Balkans | Pacific Alliance | Other LatAm |\n|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        print(f"| {a} | " + " | ".join(f"{mae(a, lambda k, h=h: k[1] == fold and k[5] == h):.3f}" for h in (1, 2, 3, 4)) + " | "
              + " | ".join(f"{mae(a, lambda k, g=g: k[1] == fold and k[3] == g):.3f}" for g in ("Europe", "Balkans", "Pacific Alliance", "Other Latin America")) + " |")
rng = random.Random(0)
print("\nfold 2022, arm - include, all horizons, 95% country bootstrap (2000 draws)\n| arm | h | difference | interval |\n|---|---|---|---|")
for a in ARMS[1:]:
    for h in ("all", 1, 4):
        byc = defaultdict(list)
        for k, x in e.items():
            if k[0] == a and k[1] == 2022 and (h == "all" or k[5] == h):
                byc[k[2]].append(x - e[("include",) + k[1:]])
        cs = list(byc)
        mean = lambda s: sum(sum(byc[c]) for c in s) / sum(len(byc[c]) for c in s)
        boot = sorted(mean([rng.choice(cs) for _ in cs]) for _ in range(2000))
        print(f"| {a} | {h} | {mean(cs):+.3f} | [{boot[50]:+.3f}, {boot[1949]:+.3f}] |")
