"""Prediction intervals for PSANH on the development folds; the rules are in DESIGN.md.
Usage: <venv python> pilot.py [combined] > results.txt"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mixed-panel"))
import mixed as m  # noqa: E402
import seasonal as sz  # noqa: E402

A, COVID, HALF, STEP, PRIOR = .1, set(m.COVID), 12, .05, 8
Q = lambda y, q: 4 * y + q - 1


def load(model="psanh"):
    """Seed-mean errors of PSANH, or of the combined PSANH (its network averaged with SARIMA where SARIMA forecasts)."""
    if model == "combined":
        runs = HERE.parent / "path-pilot" / "runs"
        net, sar = defaultdict(list), {}
        for f in sorted(runs.glob("ridge-line-20*.csv")):
            for r in csv.DictReader(open(f)):
                net[r["country"], int(r["origin"]), int(r["h"]), float(r["y"])].append(float(r["pred"]))
        for f in sorted(runs.glob("comparators-*.csv")):
            for r in csv.DictReader(open(f)):
                if r["model"] == "SARIMA" and r["pred"] not in ("", "nan"):
                    sar[r["country"], int(r["origin"]), int(r["h"]), float(r["y"])] = float(r["pred"])
        k = list(net)
        point = [(np.mean(net[x]) + sar[x]) / 2 if x in sar else np.mean(net[x]) for x in k]
        return dict(c=np.array([x[0] for x in k]), o=np.array([x[1] for x in k]), h=np.array([x[2] for x in k]),
                    e=np.array([x[3] - p for x, p in zip(k, point)]))
    preds = defaultdict(list)
    for f in sorted((HERE.parent / "path-pilot" / "runs").glob("psanh-*.csv")):
        for r in csv.DictReader(open(f)):
            preds[r["country"], int(r["origin"]), int(r["h"]), float(r["y"])].append(float(r["pred"]))
    assert all(len(v) == 3 for v in preds.values())
    k = list(preds)
    return dict(c=np.array([x[0] for x in k]), o=np.array([x[1] for x in k]), h=np.array([x[2] for x in k]),
                e=np.array([x[3] - np.mean(preds[x]) for x in k]))


def quantile(v, w, a=A):
    """(1 - a) quantile of v with weights w plus one unit of mass at infinity (Barber et al. 2023)."""
    i = np.argsort(v)
    c = np.cumsum(w[i]) / (w.sum() + 1)
    j = np.searchsorted(c, 1 - a - 1e-12)
    return v[i][j] if j < len(v) else v.max()


def history():
    """Seasonal-naive change errors of every economy and target quarter: [(country, target, error)] on h = 1 to 4."""
    d = sz.prepare()
    name = {int(d["country"][i]): d["keys"][i][0] for i in range(len(d["keys"]))}
    t = np.array([[o + h for h in m.H] for _, o in d["keys"]])
    e = d["y"] - d["snaive"]
    ok = ~np.isnan(e)
    c = np.repeat(np.array([name[int(x)] for x in d["country"]])[:, None], 4, 1)
    return c[ok], t[ok], e[ok]


def main():
    r = load(*sys.argv[1:])
    r["t"] = r["o"] + r["h"]
    group = m.s.GROUP
    r["g"] = np.array([group[c] for c in r["c"]])
    hc, ht, he = history()
    flag, hflag = np.isin(r["t"], list(COVID)), np.isin(ht, list(COVID))
    scale, k2 = np.zeros(len(r["o"])), {}
    for o in np.unique(r["o"]):
        past = ht <= o
        s = {c: max(np.sqrt(np.mean(he[past & ~hflag & (hc == c)] ** 2)), .1) for c in set(r["c"][r["o"] == o])}
        z = np.array([he[i] / s[hc[i]] if hc[i] in s else np.nan for i in np.where(past)[0]])
        f = hflag[past]
        k2[o] = max(np.nanmean(z[f] ** 2) / np.nanmean(z[~f] ** 2), 1) if f.any() else 1.
        for i in np.where(r["o"] == o)[0]:
            scale[i] = s[r["c"][i]]
    a = np.abs(r["e"])
    half = {k: np.full(len(a), np.nan) for k in "ABCDEFG"}
    level, band = defaultdict(lambda: A), {k: np.full(len(a), np.nan) for k in "ABDG"}
    own = np.full(len(a), np.nan)                                                # G's scale, frozen when issued
    start = Q(2015, 1) - 4
    for o in np.unique(r["o"][r["o"] >= Q(2013, 1)]):
        now, past = r["o"] == o, r["t"] <= o
        w = np.where(flag, 1 / k2[o], 1.)
        for h in (1, 2, 3, 4):
            ph = past & (r["h"] == h)
            for g in m.GROUPS:
                pg, n = ph & (r["g"] == g), now & (r["h"] == h) & (r["g"] == g)
                if not n.any():
                    continue
                mean_g = np.average(a[pg], weights=w[pg]) if pg.any() else np.average(a[ph], weights=w[ph])
                for i in np.where(n)[0]:
                    pc = pg & (r["c"] == r["c"][i])
                    own[i] = max(((a[pc] * w[pc]).sum() + PRIOR * mean_g) / (w[pc].sum() + PRIOR), .02)
                if o < start:
                    continue
                cell = pg if pg.sum() >= 20 else ph
                one = np.ones(len(a))
                half["A"][n], half["C"][n] = quantile(a[cell], one[cell]), quantile(a[cell], w[cell])
                u = a / scale
                half["B"][n] = quantile(u[ph], one[ph]) * scale[n]
                half["D"][n] = quantile(u[ph], w[ph]) * scale[n]
                we = w * .5 ** ((o - r["t"]) / HALF)
                half["E"][n] = quantile(u[ph], we[ph]) * scale[n]
                just = (r["t"] == o) & (r["h"] == h) & (r["g"] == g) & ~np.isnan(half["F"])
                if just.any():
                    level[g, h] += STEP * (A - (a[just] > half["F"][just]).mean())
                half["F"][n] = quantile(u[ph], w[ph], min(max(level[g, h], .005), .5)) * scale[n]
                pz = ph & ~np.isnan(own)
                half["G"][n] = (quantile(a[pz] / own[pz], w[pz]) if pz.sum() >= 20 else quantile(u[ph], w[ph])) * (
                    own[n] if pz.sum() >= 20 else scale[n])
    paths = defaultdict(dict)
    for i in range(len(a)):
        paths[r["c"][i], r["o"][i]][r["h"][i]] = i
    paths = {k: [v[h] for h in (1, 2, 3, 4)] for k, v in paths.items() if len(v) == 4}
    P = np.array(list(paths.values()))
    po = np.array([k[1] for k in paths])
    for o in np.unique(po[po >= start]):
        past, now = po + 4 <= o, po == o
        wp = np.where(flag[P].any(1), 1 / k2[o], 1.)
        mean = {(g, h): a[(r["g"] == g) & (r["h"] == h) & (r["t"] <= o)].mean() for g in m.GROUPS for h in (1, 2, 3, 4)
                if ((r["g"] == g) & (r["h"] == h) & (r["t"] <= o)).any()}
        for k in band:
            s = {"A": np.array([mean.get((g, h), np.nan) for g, h in zip(r["g"], r["h"])]), "B": scale, "D": scale, "G": own}[k]
            z = (a[P] / s[P]).max(1)
            use = past & ~np.isnan(z)
            if use.sum() < 20:
                continue
            q = quantile(z[use], wp[use] if k in "DG" else np.ones(use.sum()))
            band[k][P[now]] = q * s[P[now]]

    def score(v, keep):
        keep = keep & ~np.isnan(v)
        return (a[keep] <= v[keep]).mean(), 2 * v[keep].mean(), (2 * v[keep] + 2 / A * np.maximum(a[keep] - v[keep], 0)).mean()

    windows = {"selection, targets 2015-2019": (r["o"] >= start) & (r["t"] >= Q(2015, 1)) & (r["t"] <= Q(2019, 4)),
               "pandemic, targets 2020Q1-2021Q1": (r["t"] >= Q(2020, 1)) & (r["t"] <= Q(2021, 1)),
               "after, origins 2021Q2-2022Q3": (r["o"] >= Q(2021, 2)) & (r["o"] <= Q(2022, 3))}
    for name, w in windows.items():
        print(f"\n{name}: {w.sum()} cells\nmethod coverage width score | coverage by group {list(m.GROUPS)} | by horizon | lowest economy, economies under 80%")
        for k, v in half.items():
            by = [score(v, w & (r["g"] == g))[0] for g in m.GROUPS]
            bh = [score(v, w & (r["h"] == h))[0] for h in (1, 2, 3, 4)]
            bc = [score(v, w & (r["c"] == c))[0] for c in sorted(set(r["c"][w]))]
            c, wd, s = score(v, w)
            print(k, f"{c:.3f} {wd:.3f} {s:.3f} |", " ".join(f"{x:.2f}" for x in by), "|", " ".join(f"{x:.2f}" for x in bh), f"| {min(bc):.2f} {sum(x < .8 for x in bc)}")
        inside = w[P].all(1)
        for k, v in band.items():
            ok = inside & ~np.isnan(v[P]).any(1)
            joint = (a[P[ok]] <= v[P[ok]]).all(1).mean()
            marg = (a[P[ok]] <= half[k][P[ok]]).all(1).mean()
            print(f"path {k}: {ok.sum()} paths, all four inside the band {joint:.3f}, width {2 * v[P[ok]].mean():.3f}; inside the separate intervals {marg:.3f}")
    # paired, resampling economies: score of each candidate minus A
    rng = np.random.default_rng(0)
    eco = sorted(set(r["c"]))
    for name, w in windows.items():
        for k in "BCDEFG":
            s = lambda v: 2 * v + 2 / A * np.maximum(a - v, 0)
            diff = s(half[k]) - s(half["A"])
            by = [(diff[w & (r["c"] == c)].sum(), (w & (r["c"] == c)).sum()) for c in eco]
            by = np.array(by)
            pick = rng.integers(0, len(eco), (2000, len(eco)))
            b = by[pick].sum(1)
            lo, hi = np.quantile(b[:, 0] / b[:, 1], [.025, .975])
            print(f"{name}: {k} - A = {by[:, 0].sum() / by[:, 1].sum():+.3f} [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
