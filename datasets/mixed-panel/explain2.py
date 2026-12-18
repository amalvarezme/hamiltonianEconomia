"""Graph- and Hamiltonian-guided post-hoc readings (Results/posthoc2, Results/posthoc; without 2020-21).

R1  Transferability graph between countries: E[c, c'] = MAE of c's forecasts with donor identity c' minus
    MAE with its own identity (h=4). Split E = S + K: S symmetric (mutual similarity, the R-like part),
    K skew (directional, the J-like part). Hodge split of K on the complete graph: K = grad(s) + curl,
    s the least-squares donor potential (high s: a country whose identity serves others well).
    Stability: folds 2012-16 vs 2017-22. Use: borrowing the best early-fold donor for late folds.
R2  Interaction graph between input groups: mean Shapley interaction (negative: redundant information,
    positive: complementary), h=1 and h=4.
R3  Stock-flow ordered Shapley: credit of each group when flows precede stocks against stocks first
    (European samples with flows); the gap is the information flows and stocks share.
R4  Port-Hamiltonian dynamics of the attributions: pooled within-country fit of
    phi(o+1) - phi(o) = A phi(o) over consecutive origins, A = J - R by its skew/symmetric split;
    rotation share |J|/|A| and the largest J entries (which driver hands weight to which).
R5  Economic Hamiltonian contrast: the unemployment / long-term-share phase plane. Per country, 4-quarter
    averages (season-free) demeaned over 2000-2022; pooled 2x2 fit dz = A z; J (rotation, the
    conservative Goodwin-like cycle) against R (damping). Bootstrap over countries. Then the network's
    long-term-share Shapley value by phase quadrant of that plane.
Usage: <venv python> explain2.py
"""
import glob
from collections import defaultdict

import numpy as np

import mixed as m

COVID = (2020, 2021)
rng = np.random.default_rng(0)
F = {}
for f in sorted(glob.glob("Results/posthoc2/*/posthoc2.npz")):
    F[int(f.split("/")[-2])] = dict(np.load(f))
names = list(next(iter(F.values()))["groups"])
donors = list(next(iter(F.values()))["donors"])
CI = {c: i for i, c in enumerate(donors)}
G = m.s.GROUP

# ---------------------------------------------------------------- R1 transferability graph
def swap_matrix(years, h=4):
    err, own = defaultdict(list), defaultdict(list)
    for y in years:
        z = F[y]
        for i, key in enumerate(z["keys"]):
            c = key.split("|")[0]
            yy = z["y"][i, h - 1]
            if np.isnan(yy):
                continue
            own[c].append(abs(z["pred"][i, h - 1] - yy))
            for dj in range(len(donors)):
                err[c, dj].append(abs(z["pred_swap"][dj, i, h - 1] - yy))
    C = sorted(own)
    E = np.array([[np.mean(err[c, CI[d]]) - np.mean(own[c]) for d in C] for c in C])
    unknown = {c: np.mean(err[c, 0]) - np.mean(own[c]) for c in C}
    return C, E, unknown

def hodge(K):
    """Least-squares potential s with K_ij ~ s_j - s_i on the complete graph; returns s and gradient share."""
    n = len(K)
    s = K.mean(0)                                     # exact LS solution on a complete graph
    s -= s.mean()
    grad = s[None, :] - s[:, None]
    return s, (grad ** 2).sum() / max((K ** 2).sum(), 1e-12)

normal = [y for y in F if y not in COVID]
C, E, unknown = swap_matrix(normal)
S, K = (E + E.T) / 2, (E - E.T) / 2
s, gshare = hodge(K)
s = -s                                              # K_ij ~ s_j - s_i is the extra cost of borrowing j: low s = good donor
print("### R1 transferability graph (h=4, MAE increase when borrowing a donor's identity)")
print(f"countries {len(C)}; mean cost of a donor {E[~np.eye(len(C), dtype=bool)].mean():.3f} pp; "
      f"of an unknown identity {np.mean(list(unknown.values())):.3f} pp")
print(f"skew (directional) share of the off-diagonal energy {(K ** 2).sum() / (E ** 2).sum():.2f}; "
      f"gradient (donor ranking) share of the skew part {gshare:.2f}, curl (cycles) {1 - gshare:.2f}")
o = np.argsort(-s)
print("best donors (quality = minus potential):", [(C[i], round(float(s[i]), 3)) for i in o[:5]],
      "worst:", [(C[i], round(float(s[i]), 3)) for i in o[-3:]])
same = np.mean([S[i, j] for i in range(len(C)) for j in range(len(C)) if i != j and G[C[i]] == G[C[j]]])
diff = np.mean([S[i, j] for i in range(len(C)) for j in range(len(C)) if G[C[i]] != G[C[j]]])
print(f"symmetric cost within the same country group {same:.3f} vs across groups {diff:.3f}")
early, late = [y for y in normal if y < 2017], [y for y in normal if y >= 2017]
Ce, Ee, _ = swap_matrix(early)
Cl, El, unk_l = swap_matrix(late)
Cc = [c for c in Ce if c in Cl]
ie, il = [Ce.index(c) for c in Cc], [Cl.index(c) for c in Cc]
Ee, El = Ee[np.ix_(ie, ie)], El[np.ix_(il, il)]
off = ~np.eye(len(Cc), dtype=bool)
print(f"stability early vs late folds: E corr {np.corrcoef(Ee[off], El[off])[0, 1]:.2f}; "
      f"donor quality corr {np.corrcoef(hodge((Ee - Ee.T) / 2)[0], hodge((El - El.T) / 2)[0])[0, 1]:.2f}")
best = {c: Cc[int(np.argmin(np.where(off[i], Ee[i], np.inf)))] for i, c in enumerate(Cc)}
gain = [El[i, Cc.index(best[c])] for i, c in enumerate(Cc)]
print(f"late folds, borrowing the early-fold best donor costs {np.mean(gain):.3f} pp vs unknown identity "
      f"{np.mean([unk_l[c] for c in Cc]):.3f} pp (lower is better)")

# ---------------------------------------------------------------- R2 interaction graph
print("\n### R2 Shapley interaction graph between input groups (mean, pp; without 2020-21)")
for h in (1, 4):
    I = np.mean([F[y]["inter"][..., h - 1].mean(0) for y in normal], 0)
    pairs = sorted(((I[i, j], names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names))), key=lambda x: x[0])
    print(f"h={h} most redundant:", [(a, b, round(float(v), 4)) for v, a, b in pairs[:3]])
    print(f"h={h} most complementary:", [(a, b, round(float(v), 4)) for v, a, b in pairs[-3:]])

# ---------------------------------------------------------------- R3 stock-flow ordered Shapley
print("\n### R3 stock-flow ordered Shapley, European samples (share of total |credit|, without 2020-21)")
print("| group | symmetric h1 | flows first h1 | stocks first h1 | symmetric h4 | flows first h4 | stocks first h4 |\n|---|---|---|---|---|---|---|")
sel = {k: np.concatenate([F[y][k][[G[x.split("|")[0]] == "Europe" for x in F[y]["keys"]]] for y in normal])
       for k in ("shapley", "asym_flows_first", "asym_stocks_first")}
cols = []
for h in (1, 4):
    for k in ("shapley", "asym_flows_first", "asym_stocks_first"):
        v = np.abs(sel[k][..., h - 1]).mean(0)
        cols.append(v / v.sum())
for i, n in enumerate(names):
    print(f"| {n} | " + " | ".join(f"{100 * c[i]:.0f}%" for c in cols) + " |")

# ---------------------------------------------------------------- R4 pH dynamics of attributions
print("\n### R4 port-Hamiltonian dynamics of the attributions over consecutive origins (pooled, within country)")
for h in (1, 4):
    X, Y = [], []
    for c in C:
        seq = {}
        for y in normal:
            for i, key in enumerate(F[y]["keys"]):
                cc, o = key.split("|")
                if cc == c and not np.isnan(F[y]["y"][i, h - 1]):
                    seq[int(o)] = F[y]["shapley"][i, :, h - 1]
        if len(seq) < 8:
            continue
        mu = np.mean(list(seq.values()), 0)
        for o in seq:
            if o + 1 in seq:
                X.append(seq[o] - mu)
                Y.append(seq[o + 1] - seq[o])
    X, Y = np.array(X), np.array(Y)
    A = np.linalg.lstsq(X, Y, rcond=None)[0].T
    J, R = (A - A.T) / 2, -(A + A.T) / 2
    r2 = 1 - ((Y - X @ A.T) ** 2).sum() / ((Y - Y.mean(0)) ** 2).sum()
    rot = np.linalg.norm(J) / np.linalg.norm(A)
    boot = []
    for _ in range(300):
        b = rng.integers(0, len(X), len(X))
        Ab = np.linalg.lstsq(X[b], Y[b], rcond=None)[0].T
        boot.append(np.linalg.norm((Ab - Ab.T) / 2) / np.linalg.norm(Ab))
    top = sorted(((J[i, j], names[j], names[i]) for i in range(len(names)) for j in range(len(names)) if J[i, j] > 0), reverse=True)[:3]
    print(f"h={h}: n={len(X)}, R2 {r2:.2f}, rotation share |J|/|A| {rot:.2f} [{np.percentile(boot, 2.5):.2f}, {np.percentile(boot, 97.5):.2f}], "
          f"R eigenvalues min {np.linalg.eigvalsh(R).min():+.2f} max {np.linalg.eigvalsh(R).max():+.2f}")
    print("   largest transfers (from -> to, J):", [(a, b, round(float(v), 3)) for v, a, b in top])

# ---------------------------------------------------------------- R5 economic Hamiltonian: u / long-term share plane
print("\n### R5 unemployment / long-term-share phase plane (4-quarter averages, 2000-2022, no breaks)")
panel = m.load()
Z, DZ, owner, phase = [], [], [], {}
for c in m.COUNTRY:
    q = sorted(k for cc, k in panel if cc == c and k < m.CUTOFF)
    ma = {}
    for k in q:
        w = [panel.get((c, k - j)) for j in range(4)]
        if all(r is not None and not np.isnan(r["une15"]) and not np.isnan(r["ltu12"]) for r in w) and not any(r["brk"] for r in w[:3]):
            ma[k] = np.array([np.mean([r["une15"] for r in w]), np.mean([r["ltu12"] for r in w])])
    if len(ma) < 16:
        continue
    mu, sd = np.mean(list(ma.values()), 0), np.std(list(ma.values()), 0)
    for k in ma:
        phase[c, k] = (ma[k] - mu) / sd
        if k + 1 in ma and not panel[c, k + 1]["brk"]:
            Z.append((ma[k] - mu) / sd)
            DZ.append((ma[k + 1] - ma[k]) / sd)
            owner.append(c)
Z, DZ, owner = np.array(Z), np.array(DZ), np.array(owner)

def fit2(idx):
    A = np.linalg.lstsq(Z[idx], DZ[idx], rcond=None)[0].T
    return A, (A[1, 0] - A[0, 1]) / 2, -np.trace(A) / 2

A, w, damp = fit2(np.arange(len(Z)))
cs = sorted(set(owner))
bw, bd = [], []
for _ in range(500):
    pick = rng.choice(cs, len(cs))
    idx = np.concatenate([np.where(owner == c)[0] for c in pick])
    _, a, b = fit2(idx)
    bw.append(a)
    bd.append(b)
per = [fit2(np.where(owner == c)[0])[1] for c in cs]
print(f"countries {len(cs)}, quarterly pairs {len(Z)}; A = {np.round(A, 3).tolist()}")
print(f"rotation w (J, >0 = u leads the long-term share: counterclockwise in the (u, ltu) plane) {w:+.4f} "
      f"[{np.percentile(bw, 2.5):+.4f}, {np.percentile(bw, 97.5):+.4f}]; damping (R) {damp:+.4f} "
      f"[{np.percentile(bd, 2.5):+.4f}, {np.percentile(bd, 97.5):+.4f}]; |w|/damping {abs(w) / damp:.2f}")
print(f"countries with w > 0: {sum(x > 0 for x in per)}/{len(per)}")
lead = []
for c in cs:
    ks = sorted(k for cc, k in phase if cc == c)
    u = np.array([phase[c, k][0] for k in ks]); l = np.array([phase[c, k][1] for k in ks])
    cor = {lag: np.corrcoef(u[:len(u) - lag], l[lag:])[0, 1] for lag in range(0, 9)}
    lead.append(max(cor, key=cor.get))
print(f"lag (quarters) at which u best correlates with the later long-term share: median {np.median(lead):.0f}, "
      f"countries with lag >= 2: {sum(x >= 2 for x in lead)}/{len(lead)}")
il = names.index("long-term unemployment share")
quad = defaultdict(lambda: defaultdict(list))
for y in normal:
    for i, key in enumerate(F[y]["keys"]):
        c, o = key.split("|")
        p = phase.get((c, int(o)))
        if p is None:
            continue
        name = ("u high" if p[0] > 0 else "u low") + ", " + ("ltu high" if p[1] > 0 else "ltu low")
        for h in (1, 4):
            if not np.isnan(F[y]["y"][i, h - 1]):
                tot = np.abs(F[y]["shapley"][i, :, h - 1]).sum()
                quad[name][h].append(abs(F[y]["shapley"][i, il, h - 1]) / max(tot, 1e-9))
print("network's long-term-share credit (share of |Shapley|) by phase quadrant:",
      {k: (round(float(np.mean(v[1])), 3), round(float(np.mean(v[4])), 3), len(v[1])) for k, v in sorted(quad.items())},
      "(h=1, h=4, n)")
