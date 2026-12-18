"""Summarize the r17 re-runs R1, R3, R4 and R8 (final.py). R2 is compete.py --net final final, R5 explain.py
--dir Results/final, R6 uncertainty.py --dir Results/final, R7 explain3.py --dir Results/final.

Errors are absolute errors averaged over the three seeds per cell; differences are paired on common cells
with 95% intervals from 2,000 bootstrap draws over target quarters and, separately, over economies.
- R1: pandemic rule on folds 2021 and 2022: "final" (downweight) against arch.py's "LSTNet core + highway"
  (the same configuration at full weight) and against "exclude 2020-21".
- R3: "final" against "zero start" (seasonal levels started at zero), all folds without 2020-21, by horizon;
  by economy at one quarter with the economy's seasonal amplitude (max - min of the seed-mean profile of
  fold 2022) and the Spearman correlation between amplitude and gain.
- R4: correlation of the 28 x 4 seasonal levels between seeds (fold 2022, mean over the three pairs) and
  between the seed-mean profiles trained through 2019 (fold 2020) and through 2022 (final-profile2022).
- R8: group-out ("final, group out") against persistence (Results/rolling) on the held group's cells.
Usage: python3 finalsummary.py
"""
import csv
import glob
import random
from collections import defaultdict

import numpy as np
from scipy.stats import spearmanr

COVID = (2020, 2021)
rng = random.Random(0)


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


def boot(cells, unit):
    by = defaultdict(list)
    for k, v in cells:
        by[unit(k)].append(v)
    units = list(by)
    mean = lambda s: sum(sum(by[u]) for u in s) / sum(len(by[u]) for u in s)
    d = sorted(mean([rng.choice(units) for _ in units]) for _ in range(2000))
    return d[50], d[1949]


def contrast(a, b, label, h):
    cells = [((c, o), a[(c, o, hh)] - b[(c, o, hh)]) for (c, o, hh) in a if hh == h and (c, o, hh) in b]
    if not cells:
        return
    q = boot(cells, lambda k: k[1] + h)
    cb = boot(cells, lambda k: k[0])
    mean = sum(v for _, v in cells) / len(cells)
    print(f"| {label} | {h} | {len(cells)} | {mean:+.3f} | [{q[0]:+.3f}, {q[1]:+.3f}] | [{cb[0]:+.3f}, {cb[1]:+.3f}] |")


HEAD = "| contrast | h | n | difference | 95% quarter bootstrap | 95% country bootstrap |\n|---|---|---|---|---|---|"

print("## R1. Pandemic rule for the declared hybrid (folds 2021 and 2022)\n")
print(HEAD)
fin = errors("Results/final/*/predictions.csv", "final", folds=(2021, 2022))
full = errors("Results/arch/*/predictions.csv", "LSTNet core + highway", folds=(2021, 2022))
exc = errors("Results/final/*/predictions.csv", "exclude 2020-21", folds=(2021, 2022))
for Y in (2021, 2022):
    sel = lambda e: {k: v for k, v in e.items() if 4 * Y <= k[1] + k[2] < 4 * Y + 4}
    for h in (1, 4):
        contrast(sel(fin), sel(full), f"fold {Y}: downweight - full weight", h)
        contrast(sel(fin), sel(exc), f"fold {Y}: downweight - exclude 2020-21", h)

print("\n## R1. Mean absolute error of the declared hybrid (without 2020-21 folds)\n")
fin_all = errors("Results/final/*/predictions.csv", "final", drop_covid=True)
print("| h1 | h2 | h3 | h4 |\n|---|---|---|---|")
print("| " + " | ".join(f"{np.mean([v for k, v in fin_all.items() if k[2] == h]):.3f}" for h in (1, 2, 3, 4)) + " |")

print("\n## R3. Seasonal start: data start - zero start (without 2020-21 folds)\n")
print(HEAD)
zero = errors("Results/final/*/predictions.csv", "zero start", drop_covid=True)
for h in (1, 2, 3, 4):
    contrast(fin_all, zero, "data start - zero start", h)
prof = np.load("Results/final/2022/profiles.npz")
countries = list(prof["countries"])
P = np.mean([prof[k] for k in prof.files if k.startswith("final|")], 0)
amp = {c: float(P[i].max() - P[i].min()) for i, c in enumerate(countries)}
gain = {}
for c in countries:
    v = [fin_all[k] - zero[k] for k in fin_all if k[0] == c and k[2] == 1 and k in zero]
    if v:
        gain[c] = float(np.mean(v))
cs = sorted(gain, key=lambda c: -amp[c])
print("\nOne quarter, by economy (sorted by seasonal amplitude, fold 2022):\n")
print("| economy | amplitude (pp) | data - zero start |\n|---|---|---|")
for c in cs:
    print(f"| {c} | {amp[c]:.2f} | {gain[c]:+.3f} |")
rho = spearmanr([amp[c] for c in cs], [gain[c] for c in cs])[0]
print(f"\nSpearman(amplitude, gain) = {rho:+.2f} over {len(cs)} economies (negative: larger amplitude, larger gain).")

print("\n## R4. Stability of the learned seasonal profiles\n")
seeds = [prof[k].ravel() for k in prof.files if k.startswith("final|")]
pairs = [np.corrcoef(seeds[i], seeds[j])[0, 1] for i in range(3) for j in range(i + 1, 3)]
p19 = np.load("Results/final/2020/profiles.npz")
p22 = np.load("Results/final-profile2022/profiles.npz")
m19 = np.mean([p19[k] for k in p19.files if k.startswith("final|")], 0).ravel()
m22 = np.mean([p22[k] for k in p22.files if k.startswith("final|")], 0).ravel()
print(f"- across seeds (fold 2022): mean correlation {np.mean(pairs):.3f} (pairs {', '.join(f'{x:.3f}' for x in pairs)})")
print(f"- trained through 2019 (fold 2020) vs through 2022: correlation {np.corrcoef(m19, m22)[0, 1]:.3f}")

print("\n## R8. Group-out: declared hybrid without the group's training targets - persistence\n")
print(HEAD)
pers = errors("Results/rolling/*/predictions.csv", "persistence", drop_covid=True)
for g in sorted(glob.glob("Results/final-groupout/*")):
    go = errors(f"{g}/*/predictions.csv", "final, group out", drop_covid=True)
    inside = {k: v for k, v in fin_all.items() if any(k[0] == c for c, _, _ in go)}
    for h in (1, 4):
        contrast(go, pers, f"{g.split('/')[-1].replace('_', ' ')} out - persistence", h)
        contrast(go, inside, f"{g.split('/')[-1].replace('_', ' ')} out - trained with it", h)
