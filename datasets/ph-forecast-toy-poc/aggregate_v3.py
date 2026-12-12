#!/usr/bin/env python3
"""Aggregate v3 unit JSONs (one per scenario x panel seed) into the PREREG_v3.md contrasts.

    python aggregate_v3.py results_v3 [--out results_v3/aggregate]     (writes aggregate.json and aggregate.md)

Primary contrasts (pre-registered): per cell, D_s = MASE_pH,s - MASE_c,s over panel seeds s for c in {ar6, a};
exact two-sided Wilcoxon signed-rank (paired t alongside); Holm over family A = {short, highnoise, longh, extrap,
obs2} x {ar6, a}; family B = {base, lownoise, misspec, neg} x {ar6, a} Holm separately (descriptive). Control b
and naive are reported without a claim. H3 criteria per true-pH cell as in PREREG_v3.md section 5.
Only numbers present in the unit files are used; nothing is imputed.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

FAMILY_A = ["short", "highnoise", "longh", "extrap", "obs2"]
FAMILY_B = ["base", "lownoise", "misspec", "neg"]
ORDER = ["base", "short", "lownoise", "highnoise", "longh", "extrap", "obs2", "misspec", "neg"]
TRUE_PH = ["base", "short", "lownoise", "highnoise", "longh", "extrap", "obs2"]
COMPARATORS = ["ar6", "a"]
EXTRA = ["b_learned", "naive"]
H3A_MIN, H3B_MIN, H3C_MIN = 0.7, 0.8, 0.8


# --------------------------------------------------------------------------- statistics
def wilcoxon_exact(d):
    """Exact two-sided Wilcoxon signed-rank p (zeros dropped, mid-ranks, sign-flip distribution by DP)."""
    d = np.asarray([x for x in d if x != 0.0], float)
    n = len(d)
    if n == 0:
        return 1.0
    a = np.abs(d)
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(n)
    i = 0
    srt = a[order]
    while i < n:
        j = i
        while j + 1 < n and srt[j + 1] == srt[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    r2 = np.rint(2 * ranks).astype(int)          # doubled ranks are integers
    total = int(r2.sum())
    cnt = np.zeros(total + 1)
    cnt[0] = 1.0
    for r in r2:
        new = cnt.copy()
        new[r:] += cnt[:total + 1 - r]
        cnt = new
    obs = int(r2[d > 0].sum())
    dev = abs(obs - total / 2.0)
    s = np.arange(total + 1)
    return float(min(1.0, cnt[np.abs(s - total / 2.0) >= dev - 1e-9].sum() / 2.0 ** n))


def _betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return h


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def paired_t_p(d):
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return 1.0
    sd = d.std(ddof=1)
    if sd == 0:
        return 1.0 if d.mean() == 0 else 0.0
    t = d.mean() / (sd / math.sqrt(n))
    nu = n - 1
    return float(betainc(nu / 2.0, 0.5, nu / (nu + t * t)))


def holm(pvals):
    """Holm step-down adjusted p-values (monotone), same order as input."""
    m = len(pvals)
    order = np.argsort(pvals, kind="mergesort")
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[i]))
        adj[i] = run
    return adj.tolist()


# --------------------------------------------------------------------------- aggregation
def load(directory):
    units = {}
    for f in sorted(Path(directory).glob("*__seed*.json")):
        d = json.loads(f.read_text())
        units.setdefault(d["scenario"], {})[d["seed"]] = d
    return units


def arm_vals(cell, arm):
    return np.array([cell[s]["arms"][arm]["mase_band"] for s in sorted(cell)], float)


def contrast(cell, comp):
    ph, c = arm_vals(cell, "ph"), arm_vals(cell, comp)
    ok = np.isfinite(ph) & np.isfinite(c)
    d = (ph - c)[ok]
    n = len(d)
    return dict(n=n, mean_D=float(d.mean()) if n else None, sd_D=float(d.std(ddof=1)) if n > 1 else None,
                wins=int((d < 0).sum()), p_wilcoxon=wilcoxon_exact(d) if n else 1.0, p_t=paired_t_p(d) if n else 1.0)


def aggregate(units):
    out = dict(scenarios_present=[s for s in ORDER if s in units], n_seeds={s: len(units[s]) for s in units})
    cells = {}
    for s in out["scenarios_present"]:
        cell = units[s]
        row = dict(band=cell[next(iter(cell))]["score_band"],
                   mean_mase={a: float(np.nanmean(arm_vals(cell, a))) for a in ("ph", "a", "b_learned", "ar6", "naive")})
        row["contrasts"] = {c: contrast(cell, c) for c in COMPARATORS + EXTRA}
        cells[s] = row
    # Holm per pre-declared family (m counts declared hypotheses; a missing cell contributes p = 1)
    fam = {}
    for name, members in (("A", FAMILY_A), ("B", FAMILY_B)):
        keys = [(s, c) for s in members for c in COMPARATORS]
        ps = [cells[s]["contrasts"][c]["p_wilcoxon"] if s in cells else 1.0 for s, c in keys]
        adj = holm(ps)
        fam[name] = []
        for (s, c), p, a in zip(keys, ps, adj):
            have = s in cells
            mean_d = cells[s]["contrasts"][c]["mean_D"] if have else None
            fam[name].append(dict(scenario=s, comparator=c, n=cells[s]["contrasts"][c]["n"] if have else 0, mean_D=mean_d,
                                  p_wilcoxon=p, p_holm=a, claim_ph_favourable=bool(have and a < 0.05 and mean_d is not None and mean_d < 0)))
            if have:
                cells[s]["contrasts"][c]["p_holm"] = a
    out["cells"], out["holm_families"] = cells, fam
    # H3
    h3 = {}
    for s in TRUE_PH:
        if s not in units:
            continue
        pa = [units[s][k]["ph_analysis"] for k in sorted(units[s])]
        n = len(pa)
        gt = np.array([p["Pi_gt_placebo"] for p in pa], float)               # n x 4 (drivers 1-4 vs placebo)
        a_share = float(np.mean([p["Pi_top_over_all5_is_realized_top"] for p in pa]))
        b_share = gt.mean(0)
        sp = float(np.mean([p["spearman_Pi_vs_shapley_all5"] for p in pa]))
        h3[s] = dict(n_seeds=n, H3a_top_driver_share=a_share, H3a_pass=bool(a_share >= H3A_MIN),
                     H3b_share_Pi_gt_placebo_drivers1_4=b_share.tolist(),
                     H3b_pass_drivers1_3=bool((b_share[:3] >= H3B_MIN).all()),
                     H3b_driver4_null_miscalibrated=bool(b_share[3] >= H3B_MIN or b_share[3] <= 1 - H3B_MIN),
                     H3c_mean_spearman_Pi_vs_shapley_all5=sp, H3c_pass=bool(sp >= H3C_MIN),
                     mean_spearman_Pi_vs_realized_drivers1_4=float(np.mean([p["spearman_Pi_vs_realized_drivers1_4"] for p in pa])),
                     mean_spearman_shapley_vs_realized_drivers1_4=float(np.mean([p["spearman_shapley_vs_realized_drivers1_4"] for p in pa])),
                     mean_Pi_over_placebo=np.mean([p["Pi_over_placebo"] for p in pa], 0).tolist())
    out["h3"] = h3
    solver = {}
    for s in out["scenarios_present"]:
        sv = [units[s][k]["ph_analysis"]["solver"] for k in sorted(units[s])]
        solver[s] = dict(mean_S=float(np.mean([v["mean_S"] for v in sv])), max_S=max(v["max_S"] for v in sv),
                         mean_frac_months_at_cap=float(np.mean([v["frac_months_at_cap"] for v in sv])),
                         gate_pass_share=float(np.mean([v["gate_pass"] for v in sv])))
    out["solver"] = solver
    out["wall"] = dict(unit_seconds_mean=float(np.mean([u["unit_seconds"] for s in units for u in units[s].values()])),
                       n_units=int(sum(len(v) for v in units.values())))
    return out


def fmt(x, nd=3):
    return "-" if x is None else f"{x:.{nd}f}"


def to_markdown(a):
    L = ["# v3 aggregate", "", f"Units per scenario: {a['n_seeds']}. Band = scored horizon band; MASE = macro over countries, ensemble mean.", "",
         "## Dose table (mean MASE over seeds; D = pH minus comparator, negative favours pH)", "",
         "| scenario | band | n | pH | a | b | AR6 | naive | D vs AR6 (wins, p, p_holm) | D vs a (wins, p, p_holm) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in a["scenarios_present"]:
        c = a["cells"][s]
        m = c["mean_mase"]
        cc = []
        for k in COMPARATORS:
            x = c["contrasts"][k]
            cc.append(f"{fmt(x['mean_D'])} ({x['wins']}/{x['n']}, {fmt(x['p_wilcoxon'])}, {fmt(x.get('p_holm'))})")
        L.append(f"| {s} | h{c['band'][0]}-{c['band'][1]} | {a['n_seeds'][s]} | {fmt(m['ph'])} | {fmt(m['a'])} | {fmt(m['b_learned'])} | {fmt(m['ar6'])} | {fmt(m['naive'])} | {cc[0]} | {cc[1]} |")
    L += ["", "## Pre-registered Holm families", ""]
    for name, desc in (("A", "predicted pH-favourable (confirmatory)"), ("B", "predicted neutral / unfavourable (descriptive)")):
        L += [f"Family {name}: {desc}", "", "| scenario | comparator | n | mean D | p (Wilcoxon) | p Holm | pH-favourable claim |", "|---|---|---|---|---|---|---|"]
        for r in a["holm_families"][name]:
            L.append(f"| {r['scenario']} | {r['comparator']} | {r['n']} | {fmt(r['mean_D'])} | {fmt(r['p_wilcoxon'], 4)} | {fmt(r['p_holm'], 4)} | {r['claim_ph_favourable']} |")
        L.append("")
    L += ["## Descriptive contrasts vs control b and naive (unadjusted p, no claim)", "", "| scenario | D vs b (wins, p) | D vs naive (wins, p) |", "|---|---|---|"]
    for s in a["scenarios_present"]:
        c = a["cells"][s]["contrasts"]
        L.append(f"| {s} | {fmt(c['b_learned']['mean_D'])} ({c['b_learned']['wins']}/{c['b_learned']['n']}, {fmt(c['b_learned']['p_wilcoxon'])}) | "
                 f"{fmt(c['naive']['mean_D'])} ({c['naive']['wins']}/{c['naive']['n']}, {fmt(c['naive']['p_wilcoxon'])}) |")
    L += ["", "## H3 (true-pH scenarios)", "",
          "| scenario | n | H3a top-driver share (pass >= 0.7) | H3b share Pi_k > placebo, k=1..4 (pass k=1-3 >= 0.8; k=4 miscalibrated if >=0.8 or <=0.2) | H3c Spearman(Pi, Shapley) (pass >= 0.8) | Spearman Pi / Shapley vs realized power (drivers 1-4) |",
          "|---|---|---|---|---|---|"]
    for s, h in a["h3"].items():
        L.append(f"| {s} | {h['n_seeds']} | {fmt(h['H3a_top_driver_share'], 2)} ({h['H3a_pass']}) | {[round(v, 2) for v in h['H3b_share_Pi_gt_placebo_drivers1_4']]} "
                 f"(1-3 pass {h['H3b_pass_drivers1_3']}; 4 miscal. {h['H3b_driver4_null_miscalibrated']}) | {fmt(h['H3c_mean_spearman_Pi_vs_shapley_all5'], 2)} ({h['H3c_pass']}) | "
                 f"{fmt(h['mean_spearman_Pi_vs_realized_drivers1_4'], 2)} / {fmt(h['mean_spearman_shapley_vs_realized_drivers1_4'], 2)} |")
    L += ["", "## Solver (pH arm, test origins)", "", "| scenario | mean S | max S | share of months at cap | gate pass share |", "|---|---|---|---|---|"]
    for s, v in a["solver"].items():
        L.append(f"| {s} | {fmt(v['mean_S'], 2)} | {v['max_S']} | {fmt(v['mean_frac_months_at_cap'], 3)} | {fmt(v['gate_pass_share'], 2)} |")
    L += ["", f"Mean wall per unit in these files: {a['wall']['unit_seconds_mean']:.1f}s over {a['wall']['n_units']} units.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", type=Path)
    ap.add_argument("--out", type=Path, default=None, help="output stem (default <directory>/aggregate)")
    args = ap.parse_args()
    units = load(args.directory)
    if not units:
        raise SystemExit(f"no *__seed*.json unit files in {args.directory}")
    agg = aggregate(units)
    stem = args.out or (args.directory / "aggregate")
    stem.parent.mkdir(parents=True, exist_ok=True)
    Path(f"{stem}.json").write_text(json.dumps(agg, indent=1, sort_keys=True) + "\n")
    md = to_markdown(agg)
    Path(f"{stem}.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
