"""Checks owed by the r20 review, written to one results file (r21).

C1. Panel size up to 2022: windows and target cells of the declared panel (seasonal.prepare).
C2. The highway inside each core of the architecture factorial: "LSTNet core + highway" minus "LSTNet core + ridge"
    and "attention + highway" minus "attention + ridge", with the paired contrasts of paired.py.
C3. One-quarter error of the declared hybrid two ways: the mean over seeds of each seed's absolute error (the R1
    tables) and the absolute error of the seed-mean forecast (the post-hoc tables).
C4. Phase planes under three treatments of the season, so that the cycles cannot come from the smoothing alone:
    four-quarter moving averages (explain3.py), non-overlapping calendar-year means (one step = one year), and
    quarterly values minus each economy's quarter-of-year means (no smoothing). For each: eigenvalues of A, rotation
    w = (A21 - A12)/2, damping -tr(A)/2, the eigenvalues of R = -(A + A')/2, and over 500 country-bootstrap draws
    the share with R positive semidefinite and the interval of its smallest eigenvalue.
C6. Bootstrap-seed sensitivity of the H9 five-economy contrast: data start minus zero start at one quarter in the five
    economies with the largest fold-2022 seasonal amplitude, intervals over target quarters and over economies for
    bootstrap seeds 0 to 7 (R3 in Results/final.md uses seed 0).
C7. Seasonal amplitudes (max - min of the four seasonal levels) of fold 2022 by seed, data start and zero start, for
    the five most seasonal economies, with the lowest seed-pair correlation of the 28 x 4 profiles per start.
C5. Slutsky-Yule surrogates: within each economy the second series of the moving-average plane is shifted
    cyclically against the first by a random offset of at least two years (each series keeps its own smoothing and
    autocorrelation, the alignment between them is destroyed); 500 draws give the rotation that smoothing alone
    produces.
Usage: <venv python> checks.py > Results/checks.md
"""
import csv
import glob
from collections import defaultdict

import numpy as np

import explain3 as e3
import mixed as m
from paired import COVID, HEAD, boot, contrast, errors

DRAWS = 500


def c1():
    import seasonal as sz
    d = sz.prepare()
    ok = ~np.isnan(d["y"])
    print("## C1. Panel size (origins up to 2022)\n")
    print(f"{len(d['y'])} windows, {int(ok.sum())} target cells, {len({c for c, _ in d['keys']})} economies.\n")


def c2():
    print("## C2. The highway inside each core (architecture factorial, without 2020-21)\n")
    print(HEAD)
    for core in ("LSTNet core", "attention"):
        hw = errors("Results/arch/*/predictions.csv", f"{core} + highway", drop_covid=True)
        rd = errors("Results/arch/*/predictions.csv", f"{core} + ridge", drop_covid=True)
        for h in (1, 2, 3, 4):
            contrast(hw, rd, f"{core}: highway - ridge", h)
    print()


def c3():
    per, ens = defaultdict(list), defaultdict(list)
    for f in glob.glob("Results/final/*/predictions.csv"):
        for r in csv.DictReader(open(f)):
            if r["model"] != "final" or r["pred"] == "" or int(r["fold"]) in COVID:
                continue
            k = (r["country"], int(r["origin"]), int(r["h"]))
            per[k].append(abs(float(r["pred"]) - float(r["y"])))
            ens[k].append((float(r["pred"]), float(r["y"])))
    print("## C3. Declared hybrid, two error summaries (Results/final, without 2020-21)\n")
    print("| h | mean over seeds of the absolute error | absolute error of the seed-mean forecast |\n|---|---|---|")
    for h in (1, 2, 3, 4):
        a = [np.mean(v) for k, v in per.items() if k[2] == h]
        b = [abs(np.mean([p for p, _ in v]) - v[0][1]) for k, v in ens.items() if k[2] == h]
        print(f"| {h} | {np.mean(a):.3f} | {np.mean(b):.3f} |")
    print()


def annual(c, pair):
    out = {}
    for Y in range(2000, m.CUTOFF // 4):
        ks = range(4 * Y, 4 * Y + 4)
        v = [(e3.series(c, k, pair[0]), e3.series(c, k, pair[1])) for k in ks]
        if all(a is not None and b is not None for a, b in v) and not any(e3.brk(c, k, pair) for k in ks):
            out[Y] = np.array([np.mean([a for a, _ in v]), np.mean([b for _, b in v])])
    return out


def deseason(c, pair):
    raw = {}
    for k in range(2000 * 4, m.CUTOFF):
        a, b = e3.series(c, k, pair[0]), e3.series(c, k, pair[1])
        if a is not None and b is not None and not e3.brk(c, k, pair):
            raw[k] = np.array([a, b])
    if not raw:
        return raw
    mu = {q: np.mean([v for k, v in raw.items() if k % 4 == q], 0) for q in range(4) if any(k % 4 == q for k in raw)}
    return {k: v - mu[k % 4] for k, v in raw.items()}


def build(pair, kind):
    Z, DZ, own = [], [], []
    for c in m.COUNTRY:
        s = {"moving average": lambda: e3.averages(c, pair, m.CUTOFF), "calendar-year means": lambda: annual(c, pair),
             "quarterly, quarter-of-year means removed": lambda: deseason(c, pair)}[kind]()
        if len(s) < (6 if kind == "calendar-year means" else 16):
            continue
        mu, sd = np.mean(list(s.values()), 0), np.std(list(s.values()), 0)
        for k in s:
            if k + 1 in s and (kind == "calendar-year means" or not e3.brk(c, k + 1, pair)):
                Z.append((s[k] - mu) / sd)
                DZ.append((s[k + 1] - s[k]) / sd)
                own.append(c)
    return np.array(Z), np.array(DZ), np.array(own)


def rmin(A):
    return np.linalg.eigvalsh(-(A + A.T) / 2)


def c4(rng):
    print("## C4. Phase planes under three treatments of the season (2000-2022)\n")
    print("Steps are quarters except for calendar-year means (one step = one year). R = -(A + A')/2.\n")
    print("| plane | treatment | economies | pairs | eigenvalues of A | rotation w | damping | eigenvalues of R | "
          "R PSD share (500 draws) | 95% interval of min eig R | economies rotating with w |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for name, pair in e3.PLANES.items():
        for kind in ("moving average", "calendar-year means", "quarterly, quarter-of-year means removed"):
            Z, DZ, own = build(pair, kind)
            A, w, d = e3.fit(Z, DZ)
            cs = sorted(set(own))
            mins = []
            for _ in range(DRAWS):
                idx = np.concatenate([np.where(own == c)[0] for c in rng.choice(cs, len(cs))])
                mins.append(rmin(e3.fit(Z[idx], DZ[idx])[0])[0])
            same = sum(np.sign(e3.fit(Z[own == c], DZ[own == c])[1]) == np.sign(w) for c in cs if (own == c).sum() >= 4)
            ev = np.linalg.eigvals(A)
            evs = f"{ev[0].real:+.3f} ± {abs(ev[0].imag):.3f}i" if abs(ev[0].imag) > 1e-9 else f"{ev[0].real:+.3f}, {ev[1].real:+.3f}"
            r = rmin(A)
            print(f"| {name} | {kind} | {len(cs)} | {len(Z)} | {evs} | {w:+.3f} | {d:+.3f} | {r[0]:+.3f}, {r[1]:+.3f} | "
                  f"{np.mean(np.array(mins) >= 0):.2f} | [{np.percentile(mins, 2.5):+.3f}, {np.percentile(mins, 97.5):+.3f}] | {same}/{len(cs)} |")
    print()


def c5(rng):
    print("## C5. Slutsky-Yule surrogates for the moving-average planes (500 draws)\n")
    print("Within each economy the second series is shifted cyclically against the first by at least eight quarters.\n")
    print("| plane | observed rotation w | surrogate w, 95% range | share of surrogates with abs(w) >= observed | observed damping | surrogate damping, 95% range |")
    print("|---|---|---|---|---|---|")
    for name, pair in e3.PLANES.items():
        Z, DZ, own = build(pair, "moving average")
        _, w, d = e3.fit(Z, DZ)
        seqs = {}
        for c in m.COUNTRY:
            s = e3.averages(c, pair, m.CUTOFF)
            if len(s) < 16:
                continue
            ks = sorted(s)
            mu, sd = np.mean(list(s.values()), 0), np.std(list(s.values()), 0)
            x = np.array([(s[k] - mu) / sd for k in ks])
            steps = [i for i in range(len(ks) - 1) if ks[i + 1] == ks[i] + 1 and not e3.brk(c, ks[i + 1], pair)]
            seqs[c] = (x, steps)
        ws, ds = [], []
        for _ in range(DRAWS):
            Zs, DZs = [], []
            for x, steps in seqs.values():
                n = len(x)
                sh = int(rng.integers(8, n - 8)) if n > 16 else 0
                y = np.roll(x[:, 1], -sh)
                for i in steps:
                    j = (i + 1) % n
                    Zs.append((x[i, 0], y[i]))
                    DZs.append((x[j, 0] - x[i, 0], y[j] - y[i]))
            _, a, b = e3.fit(np.array(Zs), np.array(DZs))
            ws.append(a)
            ds.append(b)
        ws, ds = np.array(ws), np.array(ds)
        print(f"| {name} | {w:+.3f} | [{np.percentile(ws, 2.5):+.3f}, {np.percentile(ws, 97.5):+.3f}] | {np.mean(np.abs(ws) >= abs(w)):.3f} | "
              f"{d:+.3f} | [{np.percentile(ds, 2.5):+.3f}, {np.percentile(ds, 97.5):+.3f}] |")
    print()


def top5():
    prof = np.load("Results/final/2022/profiles.npz")
    countries = list(prof["countries"])
    P = np.mean([prof[k] for k in prof.files if k.startswith("final|")], 0)
    amp = {c: float(P[i].max() - P[i].min()) for i, c in enumerate(countries)}
    return sorted(amp, key=lambda c: -amp[c])[:5], prof, countries


def c6():
    top, _, _ = top5()
    fin = errors("Results/final/*/predictions.csv", "final", drop_covid=True)
    zero = errors("Results/final/*/predictions.csv", "zero start", drop_covid=True)
    cells = [((c, o), fin[(c, o, h)] - zero[(c, o, h)]) for (c, o, h) in fin if h == 1 and c in top and (c, o, h) in zero]
    print(f"## C6. H9 five-economy contrast at one quarter over bootstrap seeds ({', '.join(top)}; n = {len(cells)})\n")
    print(f"Mean difference, data start minus zero start: {np.mean([v for _, v in cells]):+.3f}.\n")
    print("| bootstrap seed | 95% quarter bootstrap | 95% country bootstrap |\n|---|---|---|")
    for seed in range(8):
        q = boot(cells, lambda k: k[1] + 1, seed)
        cb = boot(cells, lambda k: k[0], seed)
        print(f"| {seed} | [{q[0]:+.3f}, {q[1]:+.3f}] | [{cb[0]:+.3f}, {cb[1]:+.3f}] |")
    print()


def c7():
    top, prof, countries = top5()
    print("## C7. Seasonal amplitudes of fold 2022 by seed (percentage points)\n")
    print("| economy | " + " | ".join(f"{a} {s}" for a in ("data start", "zero start") for s in (801, 802, 803)) + " |")
    print("|---|" + "---|" * 6)
    for c in top:
        i = countries.index(c)
        v = [prof[f"{k}|{s}"][i] for k in ("final", "zero start") for s in (801, 802, 803)]
        print(f"| {c} | " + " | ".join(f"{x.max() - x.min():.2f}" for x in v) + " |")
    for k, name in (("final", "data start"), ("zero start", "zero start")):
        P3 = [prof[f"{k}|{s}"].ravel() for s in (801, 802, 803)]
        pairs = {(a, b): np.corrcoef(P3[i], P3[j])[0, 1] for i, a in enumerate((801, 802, 803)) for j, b in enumerate((801, 802, 803)) if i < j}
        lo = min(pairs, key=pairs.get)
        print(f"\n- {name}: lowest seed-pair correlation {pairs[lo]:.3f} (seeds {lo[0]} and {lo[1]})")
    print()


if __name__ == "__main__":
    print("# Checks owed by the r20 review\n")
    c1()
    c2()
    c3()
    c6()
    c7()
    rng = np.random.default_rng(0)
    c4(rng)
    c5(rng)
