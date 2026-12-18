"""Post-hoc readings of the trained mixed network (Results/posthoc), development folds only.

Q1  What drives the forecast at each horizon?  Share of mean |Shapley| by input group.
Q2  Do the drivers differ between regions?      The same shares per country group, h=1 and h=4.
Q3  Did the drivers change in 2020-2021?        Shares on COVID folds against the other folds.
Q4  Do the attributions move the way economics expects?  Spearman correlation between a group's
    Shapley value and the 4-quarter change of its own variable at the origin.
Q5  Post-hoc country graph: countries linked by the cosine similarity of their attribution profiles,
    clustered (average linkage); stability between folds 2012-2016 and 2017-2022.
Q6  What does the deep part add?  Variance shares of skip / deep / seasonal terms and post-hoc MAE
    without the deep term (a reading of the trained model, not a retrained ablation).
Q7  Post-hoc Hamiltonian reading (countries with flows): split the origin's E/U/I transition matrix into
    circulation (cycle affinity A = log(p_EU p_UI p_IE / p_EI p_IU p_UE), zero under detailed balance:
    the skew, J-like part) and relaxation rate (spectral gap 1 - |lambda_2|, the speed of return: the R-like
    part); correlate them with the flows' Shapley value.
Usage: <venv python> explain.py
"""
import csv
import glob
import sys
from collections import defaultdict

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.stats import spearmanr

import mixed as m

RESULTS_DIR = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "Results/posthoc"  # --dir Results/final: r17 re-runs

COVID = (2020, 2021)
sh = {}
for f in sorted(glob.glob(f"{RESULTS_DIR}/*/shapley.npz")):
    z = np.load(f)
    year = int(f.split("/")[-2])
    names = list(z["groups"])
    for i, key in enumerate(z["keys"]):
        c, o = key.split("|")
        sh[year, c, int(o)] = (z["phi"][i], z["y"][i])
panel = m.load()
GROUP = m.s.GROUP


def shares(sel, h):
    v = np.array([np.abs(phi[:, h - 1]) for (y, c, o), (phi, yy) in sh.items() if sel(y, c) and not np.isnan(yy[h - 1])])
    s = v.mean(0)
    return s / s.sum(), len(v)


def table(title, cols):
    print(f"\n### {title}\n| input group | " + " | ".join(k for k, _ in cols) + " |\n|---|" + "---|" * len(cols))
    res = [shares(sel, h)[0] for _, (sel, h) in cols]
    for i, n in enumerate(names):
        print(f"| {n} | " + " | ".join(f"{100 * r[i]:.0f}%" for r in res) + " |")


normal = lambda y, c: y not in COVID
table("Q1 share of |Shapley| by horizon (without 2020-21)", [(f"h={h}", (normal, h)) for h in (1, 2, 3, 4)])
groups = ("Europe", "Balkans", "Pacific Alliance", "Other Latin America")
table("Q2 share by country group, h=1", [(g, (lambda y, c, g=g: normal(y, c) and GROUP[c] == g, 1)) for g in groups])
table("Q2 share by country group, h=4", [(g, (lambda y, c, g=g: normal(y, c) and GROUP[c] == g, 4)) for g in groups])
table("Q3 COVID folds against the others", [("other folds h=1", (normal, 1)), ("2020-21 h=1", (lambda y, c: y in COVID, 1)),
                                            ("other folds h=4", (normal, 4)), ("2020-21 h=4", (lambda y, c: y in COVID, 4))])

print("\n### Q4 Spearman(Shapley value, 4-quarter change of the group's own variable at the origin), without 2020-21")
own = {"own unemployment history": "une15", "youth and prime-age unemployment": "une1524",
       "participation and employment": "part15", "long-term unemployment share": "ltu12",
       "unemployment by education": "une_bas", "education composition": "share_adv"}
print("| input group (variable) | h=1 | h=4 | n |\n|---|---|---|---|")
for gname, var in own.items():
    i = names.index(gname)
    out = []
    for h in (1, 4):
        a, b = [], []
        for (y, c, o), (phi, yy) in sh.items():
            if y in COVID or np.isnan(yy[h - 1]):
                continue
            x0, x4 = panel.get((c, o), {}).get(var, np.nan), panel.get((c, o - 4), {}).get(var, np.nan)
            if not (np.isnan(x0) or np.isnan(x4)):
                a.append(phi[i, h - 1])
                b.append(x0 - x4)
        out.append((spearmanr(a, b)[0], len(a)))
    print(f"| {gname} ({var}) | {out[0][0]:+.2f} | {out[1][0]:+.2f} | {out[0][1]} |")

print("\n### Q5 post-hoc country graph from attribution profiles")
def profiles(years):
    P = {}
    for c in m.COUNTRY:
        v = [np.r_[np.abs(phi[:, 0]), np.abs(phi[:, 3])] for (y, cc, o), (phi, yy) in sh.items()
             if cc == c and y in years and not np.isnan(yy).any()]
        if len(v) >= 4:
            p = np.mean(v, 0)
            P[c] = p / np.linalg.norm(p)
    return P
full = profiles(set(range(2012, 2023)) - set(COVID))
early, late = profiles(range(2012, 2017)), profiles(range(2017, 2023))
C = sorted(set(early) & set(late))
sim = lambda P: np.array([[P[a] @ P[b] for b in C] for a in C])
iu = np.triu_indices(len(C), 1)
print(f"similarity stability, folds 2012-16 vs 2017-22: corr {np.corrcoef(sim(early)[iu], sim(late)[iu])[0, 1]:.2f} ({len(C)} countries)")
Cf = sorted(full)
X = np.array([full[c] for c in Cf])
lab = fcluster(linkage(X, "average", metric="cosine"), 4, "maxclust")
for k in sorted(set(lab)):
    print(f"cluster {k}: " + ", ".join(f"{c} ({GROUP[c][:3]})" for c, l in zip(Cf, lab) if l == k))

print("\n### Q6 what the deep part adds (post-hoc reading), without 2020-21")
rows = [r for f in sorted(glob.glob(f"{RESULTS_DIR}/*/rows.csv")) for r in csv.DictReader(open(f)) if int(r["fold"]) not in COVID]
print("| h | var share skip | deep | seasonal | MAE full | MAE without deep | MAE without seasonal |\n|---|---|---|---|---|---|---|")
for h in "1234":
    R = [r for r in rows if r["h"] == h]
    sk, dp, se = (np.array([float(r[k]) for r in R]) for k in ("skip", "deep", "seasonal"))
    tot = sk.var() + dp.var() + se.var()
    y, p = np.array([float(r["y"]) for r in R]), np.array([float(r["pred"]) for r in R])
    mae = lambda q: np.mean(np.abs(y - q))
    print(f"| {h} | {sk.var() / tot:.0%} | {dp.var() / tot:.0%} | {se.var() / tot:.0%} | {mae(p):.3f} | {mae(p - dp):.3f} | {mae(p - se):.3f} |")
print("deep term helps most where (MAE without deep - full, h=4, by group):",
      {g: round(float(np.mean([abs(float(r['y']) - float(r['pred']) + float(r['deep'])) - abs(float(r['y']) - float(r['pred']))
                                for r in rows if r['h'] == '4' and r['group'] == g])), 3) for g in groups})

print("\n### Q7 post-hoc Hamiltonian reading of the flows (European origins with flows, without 2020-21)")
i_f = names.index("labour-market flows")
A_, gap, ph1, ph4 = [], [], [], []
for (y, c, o), (phi, yy) in sh.items():
    r = panel.get((c, o), {})
    if y in COVID or "p_EU" not in r or np.isnan(yy[[0, 3]]).any():
        continue
    P = np.array([[1 - r["p_EU"] - r["p_EI"], r["p_EU"], r["p_EI"]], [r["p_UE"], 1 - r["p_UE"] - r["p_UI"], r["p_UI"]],
                  [r["p_IE"], r["p_IU"], 1 - r["p_IE"] - r["p_IU"]]])
    if (P <= 0).any():
        continue
    A_.append(np.log(r["p_EU"] * r["p_UI"] * r["p_IE"] / (r["p_EI"] * r["p_IU"] * r["p_UE"])))
    gap.append(1 - sorted(np.abs(np.linalg.eigvals(P)))[-2])
    ph1.append(phi[i_f, 0])
    ph4.append(phi[i_f, 3])
A_, gap, ph1, ph4 = map(np.array, (A_, gap, ph1, ph4))
print(f"n={len(A_)}; median |affinity| {np.median(np.abs(A_)):.3f}; median spectral gap {np.median(gap):.3f}")
for nm, v in (("|circulation affinity|", np.abs(A_)), ("circulation affinity (signed)", A_), ("relaxation rate (spectral gap)", gap)):
    print(f"Spearman with |phi_flows| h=1 {spearmanr(v, np.abs(ph1))[0]:+.2f}, h=4 {spearmanr(v, np.abs(ph4))[0]:+.2f};"
          f" with signed phi_flows h=1 {spearmanr(v, ph1)[0]:+.2f}, h=4 {spearmanr(v, ph4)[0]:+.2f}  [{nm}]")
