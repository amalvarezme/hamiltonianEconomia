"""90% prediction intervals for the mixed network, scored on folds 2014-2022 (development targets only).

Every calibrated method uses only residuals of earlier folds (fold Y is calibrated on folds < Y, which
were complete before Y began). Methods:
- seed range: min..max of the three seeds.
- MC dropout: mean +- 1.645 sd over 150 stochastic passes (3 seeds x 50).
- conformal, by horizon: point +- q, q the finite-sample (1-a) quantile of earlier |errors| at that h.
- conformal, by horizon and group: the same within the country group (falls back to h when < 20).
- conformal, scaled: |error| / country scale (seasonal-naive RMS on the fold's training labels), so the
  interval widens for volatile countries: point +- q * scale.
- conformal, scaled + ACI: the scaled method with its level adapted after each fold by
  a_{Y+1} = a_Y + g (a - miss_Y), g = 0.05 (adaptive conformal inference applied fold by fold).
- conformalized MC dropout: |error| / MC sd.
Scores: coverage, mean width (pp) and interval score (width + 2/a * distance outside), by horizon and group.
Usage: python3 uncertainty.py [--no-covid]  (drops 2020-21 targets from the scores, not from calibration)
"""
import csv
import glob
import math
import sys
from collections import defaultdict

RESULTS_DIR = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "Results/posthoc"  # --dir Results/final: r17 re-runs

A, GAMMA, FIRST = .1, .05, 2014


def load_rows(*dirs):
    """rows.csv of every fold under each results directory, numbers parsed (protocol v05 passes two)."""
    out = [r for d in dirs for f in sorted(glob.glob(f"{d}/*/rows.csv")) for r in csv.DictReader(open(f))]
    for r in out:
        for k in ("y", "pred", "mc_mean", "mc_sd", "scale", "seed801", "seed802", "seed803"):
            r[k] = float(r[k])
        r["fold"], r["h"] = int(r["fold"]), int(r["h"])
    return out


rows = load_rows(RESULTS_DIR)


def quantile(v, a):
    v = sorted(v)
    k = min(len(v) - 1, math.ceil((len(v) + 1) * (1 - a)) - 1)
    return v[k] if v else float("inf")


def intervals(rows=rows, years=range(FIRST, 2023)):
    """Every method's interval per scored row; fold Y is calibrated on the rows of folds before Y."""
    out = defaultdict(list)
    aci = defaultdict(lambda: A)
    for Y in years:
        past = [r for r in rows if r["fold"] < Y]
        now = [r for r in rows if r["fold"] == Y]
        for h in (1, 2, 3, 4):
            ph = [r for r in past if r["h"] == h]
            q_h = quantile([abs(r["y"] - r["pred"]) for r in ph], A)
            q_s = quantile([abs(r["y"] - r["pred"]) / r["scale"] for r in ph], A)
            q_a = quantile([abs(r["y"] - r["pred"]) / r["scale"] for r in ph], min(max(aci[h], .001), .999))
            q_m = quantile([abs(r["y"] - r["mc_mean"]) / max(r["mc_sd"], 1e-3) for r in ph], A)
            q_g = {}
            for g in {r["group"] for r in now}:
                pg = [abs(r["y"] - r["pred"]) for r in ph if r["group"] == g]
                q_g[g] = quantile(pg, A) if len(pg) >= 20 else q_h
            miss = []
            for r in (r for r in now if r["h"] == h):
                p, s = r["pred"], r["scale"]
                seeds = [r["seed801"], r["seed802"], r["seed803"]]
                cand = {"seed range": (min(seeds), max(seeds)),
                        "MC dropout": (r["mc_mean"] - 1.645 * r["mc_sd"], r["mc_mean"] + 1.645 * r["mc_sd"]),
                        "conformal, by horizon": (p - q_h, p + q_h),
                        "conformal, by horizon and group": (p - q_g[r["group"]], p + q_g[r["group"]]),
                        "conformal, scaled": (p - q_s * s, p + q_s * s),
                        "conformal, scaled + ACI": (p - q_a * s, p + q_a * s),
                        "conformalized MC dropout": (r["mc_mean"] - q_m * max(r["mc_sd"], 1e-3),
                                                     r["mc_mean"] + q_m * max(r["mc_sd"], 1e-3))}
                for k, iv in cand.items():
                    out[k].append((r, iv))
                lo, hi = cand["conformal, scaled + ACI"]
                miss.append(not lo <= r["y"] <= hi)
            aci[h] += GAMMA * (A - sum(miss) / max(len(miss), 1))
    return out


def score(pairs):
    cov = sum(lo <= r["y"] <= hi for r, (lo, hi) in pairs) / len(pairs)
    width = sum(hi - lo for _, (lo, hi) in pairs) / len(pairs)
    isc = sum(hi - lo + 2 / A * (max(lo - r["y"], 0) + max(r["y"] - hi, 0)) for r, (lo, hi) in pairs) / len(pairs)
    return cov, width, isc


if __name__ == "__main__":
    covid = "--no-covid" not in sys.argv
    res = intervals()
    keep = lambda pairs: [(r, iv) for r, iv in pairs if covid or r["fold"] not in (2020, 2021)]
    print("| method | coverage | width | interval score | coverage h=1 / h=4 | coverage Europe / Balkans / Pacific Alliance / Other LatAm |")
    print("|---|---|---|---|---|---|")
    for k, pairs in res.items():
        p = keep(pairs)
        c, w, s = score(p)
        byh = [score([x for x in p if x[0]["h"] == h])[0] for h in (1, 4)]
        byg = [score([x for x in p if x[0]["group"] == g])[0] for g in ("Europe", "Balkans", "Pacific Alliance", "Other Latin America")]
        print(f"| {k} | {c:.3f} | {w:.3f} | {s:.3f} | {byh[0]:.2f} / {byh[1]:.2f} | " + " / ".join(f"{v:.2f}" for v in byg) + " |")
