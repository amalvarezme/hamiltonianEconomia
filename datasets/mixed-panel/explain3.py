"""Economic Hamiltonian contrasts in the post-hoc setting (development targets only).

Four phase planes, each from 4-quarter averages (season-free) of quarterly data, standardized within
country, pooled fit dz = A z of the quarterly change, split into rotation J (conservative cycle) and
damping R; country-cluster bootstrap; share of countries rotating the same way; lead of the first
variable. Conventions: w > 0 = counterclockwise with the first variable on the x axis.
- LTU plane      (unemployment rate, long-term share)      expected counterclockwise (LTU lags u)
- Beveridge      (unemployment rate, vacancy rate)         expected counterclockwise
- Goodwin        (employment rate = 100 - u, wage share)   expected counterclockwise and conservative (R ~ 0)
- Informality    (unemployment rate, informal employment share; ILOSTAT EMP_NIFL from the local
                  colombia-contrast-panel: Latin America and the Balkans, no expected sign stated in advance)
Then the post-hoc question for the trained network (Results/posthoc rows): does the cycle explain what the
network misses? For each fold Y the plane is fitted on quarters before Y only; its implied h-quarter change
of the unemployment rate at the origin is correlated with the network's error y - pred (country-cluster
bootstrap). Vacancies, the wage share and informality are not network inputs; the long-term share is.
Usage: <venv python> explain3.py
"""
import csv
import glob
import sys
import gzip
from pathlib import Path
from collections import defaultdict

import numpy as np
from scipy.stats import spearmanr

import eurostat
import mixed as m

RESULTS_DIR = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "Results/posthoc"  # --dir Results/final: r17 re-runs

rng = np.random.default_rng(0)
panel = m.load()
est = eurostat.load()


def informality():
    """ILOSTAT quarterly informal employment share, both sexes (EMP_NIFL, local colombia-contrast-panel)."""
    out, brk_ = {}, set()
    with gzip.open(Path(m.HERE).parent / "colombia-contrast-panel" / "panel.csv.gz", "rt") as fh:
        for r in csv.DictReader(fh):
            if r["freq"] == "Q" and r["sex"] == "T" and r["variable"] == "informal_rate" and r["age"] in ("", "15+"):
                y, q = r["period"].split("-Q")
                k = int(y) * 4 + int(q) - 1
                out[(r["country"], k)] = float(r["value"])
                if r["is_break"] == "True":
                    brk_.add((r["country"], k))
    return out, brk_


inf, inf_brk = informality()


def series(c, k, var):
    if var == "u":
        r = panel.get((c, k))
        return None if r is None or np.isnan(r["une15"]) else r["une15"]
    if var == "e":
        x = series(c, k, "u")
        return None if x is None else 100 - x
    if var == "ltu":
        r = panel.get((c, k))
        return None if r is None or np.isnan(r["ltu12"]) else r["ltu12"]
    if var == "inf":
        return inf.get((c, k))
    r = est.get((c, k), {})
    return r.get({"v": "vacancy", "w": "wage_share"}[var])


def brk(c, k, pair=()):
    if "inf" in pair and (c, k) in inf_brk:
        return True
    return bool(panel.get((c, k), {}).get("brk")) or bool(est.get((c, k), {}).get("brk_v")) or bool(est.get((c, k), {}).get("brk_w"))


def averages(c, pair, until):
    out = {}
    for k in range(2000 * 4, until):
        vals = [(series(c, k - j, pair[0]), series(c, k - j, pair[1])) for j in range(4)]
        if all(a is not None and b is not None for a, b in vals) and not any(brk(c, k - j, pair) for j in range(3)):
            out[k] = np.array([np.mean([a for a, _ in vals]), np.mean([b for _, b in vals])])
    return out


def plane(pair, until=m.CUTOFF):
    Z, DZ, own, std = [], [], [], {}
    for c in m.COUNTRY:
        ma = averages(c, pair, until)
        if len(ma) < 16:
            continue
        mu, sd = np.mean(list(ma.values()), 0), np.std(list(ma.values()), 0)
        std[c] = (mu, sd)
        for k in ma:
            if k + 1 in ma and not brk(c, k + 1, pair):
                Z.append((ma[k] - mu) / sd)
                DZ.append((ma[k + 1] - ma[k]) / sd)
                own.append(c)
    return np.array(Z), np.array(DZ), np.array(own), std


def fit(Z, DZ):
    A = np.linalg.lstsq(Z, DZ, rcond=None)[0].T
    return A, (A[1, 0] - A[0, 1]) / 2, -np.trace(A) / 2


PLANES = {"LTU plane (u, long-term share)": ("u", "ltu"), "Beveridge (u, vacancies)": ("u", "v"),
          "Goodwin (employment rate, wage share)": ("e", "w"),
          "Informality (u, informal employment share)": ("u", "inf")}
def main():
    print("### Phase-plane contrasts, 2000-2022 (A fitted on the whole period: descriptive)")
    print("| plane | countries | pairs | rotation w (J) | damping (R) | w/damping | same sign | period (years) | lead of x over y (quarters, median) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, pair in PLANES.items():
        Z, DZ, own, std = plane(pair)
        A, w, d = fit(Z, DZ)
        cs = sorted(set(own))
        bw, bd = [], []
        for _ in range(500):
            idx = np.concatenate([np.where(own == c)[0] for c in rng.choice(cs, len(cs))])
            _, a, b = fit(Z[idx], DZ[idx])
            bw.append(a)
            bd.append(b)
        per = [fit(Z[own == c], DZ[own == c])[1] for c in cs]
        ev = np.linalg.eigvals(A)
        period = 2 * np.pi / abs(ev[0].imag) / 4 if abs(ev[0].imag) > 1e-9 else float("inf")
        lead = []
        for c in cs:
            ma = averages(c, pair, m.CUTOFF)
            ks = sorted(ma)
            x, y = np.array([ma[k][0] for k in ks]), np.array([ma[k][1] for k in ks])
            cor = {lag: np.corrcoef(x[max(0, -lag):len(x) - max(0, lag)], y[max(0, lag):len(y) - max(0, -lag)])[0, 1] for lag in range(-8, 9)}
            sign = 1 if np.median([v for v in cor.values()]) >= 0 else -1
            lead.append(max(cor, key=lambda l: sign * cor[l]))
        same = sum(np.sign(p) == np.sign(w) for p in per)
        print(f"| {name} | {len(cs)} | {len(Z)} | {w:+.3f} [{np.percentile(bw, 2.5):+.3f}, {np.percentile(bw, 97.5):+.3f}] | "
              f"{d:+.3f} [{np.percentile(bd, 2.5):+.3f}, {np.percentile(bd, 97.5):+.3f}] | {abs(w) / d if d > 0 else float('inf'):.2f} | "
              f"{same}/{len(cs)} | {period:.1f} | {np.median(lead):+.0f} |")

    print("\n### Does the cycle explain the network's errors? (fold-honest planes, without 2020-21)")
    rows = [r for f in sorted(glob.glob(f"{RESULTS_DIR}/*/rows.csv")) for r in csv.DictReader(open(f))
            if int(r["fold"]) not in (2020, 2021)]
    cycle_table(rows)


def cycle_table(rows, result=None):
    """H11 (Ec. 9): Spearman(error, cycle-implied change of u) per plane and horizon, planes refitted before each
    fold. Prints the table; when `result` is a dict, also stores per (plane, h) the records and statistics."""
    print("| plane | h | n (countries) | Spearman(error, cycle-implied change of u) | 95% country bootstrap | MAE network | MAE network + b * implied (b from earlier folds) |")
    print("|---|---|---|---|---|---|---|")
    for name, pair in PLANES.items():
        cache = {}
        for Y in sorted({int(r["fold"]) for r in rows}):
            Z, DZ, own, std = plane(pair, until=4 * Y)
            if len(Z) < 50:
                continue
            cache[Y] = (fit(Z, DZ)[0], std)
        for h in (1, 4):
            recs = []
            for r in rows:
                Y, c, o = int(r["fold"]), r["country"], int(r["origin"])
                if int(r["h"]) != h or Y not in cache or c not in cache[Y][1]:
                    continue
                A, std = cache[Y]
                ma = averages(c, pair, o + 1).get(o)
                if ma is None:
                    continue
                mu, sd = std[c]
                z = (ma - mu) / sd
                dz = (np.linalg.matrix_power(np.eye(2) + A, h) - np.eye(2)) @ z
                du = dz[0] * sd[0] * (-1 if pair[0] == "e" else 1)
                recs.append((Y, c, float(r["y"]) - float(r["pred"]), du, float(r["y"]), float(r["pred"])))
            if len(recs) < 30:
                print(f"| {name} | {h} | {len(recs)} | — | — | — | — |")
                continue
            R = np.array([x[2:] for x in recs])
            cs = np.array([x[1] for x in recs])
            rho = spearmanr(R[:, 0], R[:, 1])[0]
            uc = sorted(set(cs))
            boot = [spearmanr(*R[np.concatenate([np.where(cs == c)[0] for c in rng.choice(uc, len(uc))])][:, :2].T)[0] for _ in range(300)]
            adj = []
            for i, (Y, c, e, du, y, p) in enumerate(recs):
                past = np.array([[x[2], x[3]] for x in recs if x[0] < Y])
                b = (past[:, 0] @ past[:, 1]) / max(past[:, 1] @ past[:, 1], 1e-9) if len(past) >= 30 else 0.
                adj.append(abs(y - p - b * du))
            print(f"| {name} | {h} | {len(recs)} ({len(uc)}) | {rho:+.2f} | [{np.percentile(boot, 2.5):+.2f}, {np.percentile(boot, 97.5):+.2f}] | "
                  f"{np.mean(np.abs(R[:, 0])):.3f} | {np.mean(adj):.3f} |")
            if result is not None:
                result[name, h] = dict(records=recs, rho=float(rho), lo=float(np.percentile(boot, 2.5)),
                                       hi=float(np.percentile(boot, 97.5)), countries=len(uc), draws=[float(b) for b in boot],
                                       mae=float(np.mean(np.abs(R[:, 0]))), mae_adjusted=float(np.mean(adj)))


if __name__ == "__main__":
    main()
