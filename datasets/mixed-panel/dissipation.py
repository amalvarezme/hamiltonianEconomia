"""Does the relaxation rate of the labour-market flow chain explain how much the network relies on the flows? (r18 check)

explain.py Q7 reads each European origin's employment / unemployment / inactivity transition matrix P as a
Markov chain and splits it into circulation (cycle affinity, the skew, J-like part) and relaxation rate (spectral
gap 1 - |lambda_2|, the speed of return to the stationary state: the R-like part), and correlates them with
the Shapley value of the flows group. On the r17 hybrid the relaxation-rate correlation was about -0.48, against
-0.10 on the r16 hybrid. This script tests whether that holds as a statement about the dynamics or only
reflects differences between countries:

- pooled Spearman with a 95% interval from 2,000 bootstrap draws over countries (seeded);
- between countries: Spearman of the country means;
- within countries: Spearman after removing each country's mean from both variables (country-demeaned),
  with its own country bootstrap, and the number of countries whose own correlation has the pooled sign;
- scale control: the flows' share of the total absolute Shapley value of the origin, |phi_flows| / sum |phi|,
  besides |phi_flows| itself, because a volatile country has larger attributions of every group.
Origins in folds 2020 and 2021 are left out, as in explain.py.
Usage: <venv python> dissipation.py [DIR ...]   (default Results/final Results/final0 Results/posthoc)
"""
import glob
import random
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import spearmanr

import mixed as m

COVID = (2020, 2021)
DRAWS = 2000


def records(d):
    panel = m.load()
    out = []
    for f in sorted(glob.glob(f"{d}/*/shapley.npz")):
        z = np.load(f)
        year = int(f.split("/")[-2])
        if year in COVID:
            continue
        i_f = list(z["groups"]).index("labour-market flows")
        for i, key in enumerate(z["keys"]):
            c, o = key.split("|")
            r = panel.get((c, int(o)), {})
            phi, y = z["phi"][i], z["y"][i]
            if "p_EU" not in r or np.isnan(y[[0, 3]]).any():
                continue
            P = np.array([[1 - r["p_EU"] - r["p_EI"], r["p_EU"], r["p_EI"]],
                          [r["p_UE"], 1 - r["p_UE"] - r["p_UI"], r["p_UI"]],
                          [r["p_IE"], r["p_IU"], 1 - r["p_IE"] - r["p_IU"]]])
            if (P <= 0).any():
                continue
            gap = 1 - sorted(np.abs(np.linalg.eigvals(P)))[-2]
            aff = np.log(r["p_EU"] * r["p_UI"] * r["p_IE"] / (r["p_EI"] * r["p_IU"] * r["p_UE"]))
            row = dict(c=c, gap=gap, aff=abs(aff))
            for j, h in ((0, 1), (3, 4)):
                row[f"abs{h}"] = abs(phi[i_f, j])
                row[f"share{h}"] = abs(phi[i_f, j]) / max(np.abs(phi[:, j]).sum(), 1e-12)
            out.append(row)
    return out


def demean(rows, k):
    mu = defaultdict(list)
    for r in rows:
        mu[r["c"]].append(r[k])
    mu = {c: np.mean(v) for c, v in mu.items()}
    return np.array([r[k] - mu[r["c"]] for r in rows])


def rho(rows, x, y, within=False):
    if within:
        return spearmanr(demean(rows, x), demean(rows, y))[0]
    return spearmanr([r[x] for r in rows], [r[y] for r in rows])[0]


def boot(rows, x, y, within=False):
    vals = draws(rows, x, y, within)
    return np.percentile(vals, 2.5), np.percentile(vals, 97.5)


def draws(rows, x, y, within=False):
    """The country-bootstrap Spearman draws (seeded), countries drawn twice counted as two."""
    rng = random.Random(0)
    by = defaultdict(list)
    for r in rows:
        by[r["c"]].append(r)
    cs = sorted(by)
    vals = []
    for _ in range(DRAWS):
        sample = []
        for k, c in enumerate(rng.choice(cs) for _ in cs):
            sample += [dict(r, c=f"{c}#{k}") for r in by[c]]     # a country drawn twice counts as two
        v = rho(sample, x, y, within)
        if not np.isnan(v):
            vals.append(v)
    return vals


def report(d):
    rows = records(d)
    cs = sorted({r["c"] for r in rows})
    print(f"\n### {d}: {len(rows)} origins with linked flows, {len(cs)} European and Balkan economies (without 2020-21)")
    print("| variable | target | pooled | 95% country bootstrap | between countries (n) | within countries | 95% country bootstrap | countries with the pooled sign |")
    print("|---|---|---|---|---|---|---|---|")
    for x, xn in (("gap", "relaxation rate (spectral gap)"), ("aff", "|circulation affinity|")):
        for yk, yn in (("abs1", "|phi_flows| h=1"), ("abs4", "|phi_flows| h=4"), ("share1", "flows share h=1"), ("share4", "flows share h=4")):
            p = rho(rows, x, yk)
            lo, hi = boot(rows, x, yk)
            means = defaultdict(list)
            for r in rows:
                means[r["c"]].append((r[x], r[yk]))
            mx = [np.mean([a for a, _ in v]) for v in means.values()]
            my = [np.mean([b for _, b in v]) for v in means.values()]
            bw = spearmanr(mx, my)[0]
            w = rho(rows, x, yk, within=True)
            wlo, whi = boot(rows, x, yk, within=True)
            own = [spearmanr([a for a, _ in v], [b for _, b in v])[0] for v in means.values() if len(v) >= 5]
            same = sum(np.sign(o) == np.sign(p) for o in own if not np.isnan(o))
            print(f"| {xn} | {yn} | {p:+.2f} | [{lo:+.2f}, {hi:+.2f}] | {bw:+.2f} ({len(mx)}) | {w:+.2f} | [{wlo:+.2f}, {whi:+.2f}] | {same}/{len(own)} |")


if __name__ == "__main__":
    for d in sys.argv[1:] or ("Results/final", "Results/final0", "Results/posthoc"):
        report(d)
