"""Reproduction check of arm A, then MAE tables, contrasts and the DESIGN.md decision rule.

Arm A: the stored hybrid (Results/final) and pooled ridge (Results/rolling) of mixed-panel; the local linear
model regenerated here with the committed code (Results/A), a recorded departure. A fold whose hybrid or
ridge rerun differs from the stored rows by more than 0.001 pp leaves every table.
Usage: <venv python> pilot_summary.py   -> Results/summary.json, Results/summary.md
"""
import csv
import json

import numpy as np

import gdp  # noqa: I001  (puts mixed-panel on the path)
import paired

FOLDS, H, COVID = tuple(range(2012, 2023)), (1, 2, 3, 4), (2020, 2021)
MODELS = ("final", "ridge", "local linear")
TITLE = {"final": "frozen hybrid", "ridge": "pooled ridge", "local linear": "local linear"}
STORED = {"final": ("final", "final"), "ridge": ("rolling", "pooled ridge + country effects, all inputs")}
CONTRASTS = (("B", "A"), ("C", "A"), ("D", "A"), ("B", "D"))
PERIODS = ("without 2020-21", "2020-21")
OUT = gdp.HERE / "Results"


def read(path, model):
    return {(r["seed"], r["country"], r["origin"], r["h"]): (float(r["y"]), float(r["pred"]))
            for r in csv.DictReader(open(path)) if r["model"] == model and r["pred"] != ""}


def reproduces(a, b):
    """(passes, max deviation) of two {cell: (y, pred)} tables."""
    if not a or a.keys() != b.keys():
        return False, float("nan")
    d = max(max(abs(a[k][0] - b[k][0]), abs(a[k][1] - b[k][1])) for k in a)
    return d <= .001 + 1e-9, float(d)


def common(e):
    keys = set.intersection(*(set(v) for v in e.values()))
    return {a: {k: v for k, v in x.items() if k in keys} for a, x in e.items()}


def errors(model, folds):
    """arm -> {(country, origin, h): absolute error, seed-averaged}, on the cells all four arms predict."""
    e = {}
    for arm in "ABCD":
        e[arm] = {}
        for y in folds:
            if arm == "A" and model in STORED:
                folder, name = STORED[model]
                e[arm] |= paired.errors(str(gdp.PANEL / f"Results/{folder}/{y}/predictions.csv"), name)
            else:
                e[arm] |= paired.errors(str(OUT / f"{arm}/{y}/predictions.csv"), model)
    return common(e)


def mae(e, h, countries):
    v = [x for k, x in e.items() if k[2] == h and k[0] in countries]
    return float(np.mean(v)), len(v)


def contrast(a, b, h, countries):
    cells = [((c, o), a[c, o, hh] - b[c, o, hh]) for (c, o, hh) in a if hh == h and c in countries]
    r = dict(n=len(cells), diff=float(np.mean([v for _, v in cells])))
    for unit, f in (("quarter", lambda k: k[1] + h), ("economy", lambda k: k[0])):
        if unit == "economy" and len(countries) == 1:
            continue
        d = paired.draws(cells, f)
        r[unit] = dict(lower=d[99], upper=d[1899])
    return r


def main():
    check, bad = {}, set()
    for y in FOLDS:
        for model, (folder, name) in STORED.items():
            ok, dev = reproduces(read(OUT / f"A/{y}/predictions.csv", model),
                                 read(gdp.PANEL / f"Results/{folder}/{y}/predictions.csv", name))
            check[f"{y} {model}"] = dict(passes=ok, max_deviation=dev)
            if not ok:
                bad.add(y)
    used = [y for y in FOLDS if y not in bad]
    every = gdp.m.s.COUNTRIES
    sets = {"all": every}
    sets |= {g: tuple(c for c in every if gdp.m.s.GROUP[c] == g) for g in gdp.m.GROUPS}
    sets |= {c: (c,) for c in ("COL", "CHL", "MEX", "PER")}
    res = dict(folds_used=used, folds_excluded=sorted(bad), reproduction=check, mae={}, contrasts={})
    for model in MODELS:
        for period in PERIODS:
            e = errors(model, [y for y in used if (y in COVID) == (period == "2020-21")])
            for name, cs in sets.items():
                key = f"{model}|{period}|{name}"
                res["mae"][key] = {h: dict({a: mae(e[a], h, cs)[0] for a in "ABCD"}, n=mae(e["A"], h, cs)[1]) for h in H}
                res["contrasts"][key] = {f"{a}-{b}": {h: contrast(e[a], e[b], h, cs) for h in H} for a, b in CONTRASTS}
    main_key = "final|without 2020-21|all"
    upper = {(a, h, u): res["contrasts"][main_key][f"{a}-A"][h][u]["upper"]
             for a in "BC" for h in H for u in ("quarter", "economy")}
    res["decision"] = gdp.decide(upper, {(a, h): res["mae"][main_key][h][a] for a in "ABCD" for h in H})
    (OUT / "summary.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "summary.md").write_text(markdown(res, sets))
    print("excluded folds", sorted(bad), "worth", res["decision"]["worth"])


def markdown(res, sets):
    L = ["# GDP input pilot: all tables", "", f"Folds used: {res['folds_used']}; excluded: {res['folds_excluded']}.",
         "Differences in pp of absolute error; negative favours the first arm. Bounds are one-sided 95% (lower, upper),",
         "2,000 draws, seed 0. Arms: A none, B GDP at origin, C GDP lagged, D another economy's GDP.", "",
         "## Reproduction of arm A", "", "| fold model | passes | max deviation |", "|---|---|---|"]
    L += [f"| {k} | {v['passes']} | {v['max_deviation']:.4f} |" for k, v in res["reproduction"].items()]
    L += ["", "## Decision rule (frozen hybrid, without 2020-21)", "", "| line | holds |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in res["decision"]["lines"].items()]
    L += ["", f"Passes at h=1: {res['decision']['passes'][1]}; at h=4: {res['decision']['passes'][4]}; "
              f"no horizon worse: {res['decision']['no_horizon_worse']}; **GDP worth a redesign: {res['decision']['worth']}**."]
    bound = lambda r, u: f"[{r[u]['lower']:+.3f}, {r[u]['upper']:+.3f}]" if u in r else "n/a"
    for model in MODELS:
        for period in PERIODS:
            for name in sets:
                key = f"{model}|{period}|{name}"
                L += ["", f"## {TITLE[model]}, {period}, {name}", "", "| h | n | A | B | C | D |", "|---|---|---|---|---|---|"]
                L += [f"| {h} | {v['n']} | " + " | ".join(f"{v[a]:.3f}" for a in "ABCD") + " |"
                      for h, v in res["mae"][key].items()]
                L += ["", "| contrast | h | difference | quarter bounds | economy bounds |", "|---|---|---|---|---|"]
                L += [f"| {c} | {h} | {r['diff']:+.3f} | {bound(r, 'quarter')} | {bound(r, 'economy')} |"
                      for c, by in res["contrasts"][key].items() for h, r in by.items()]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
