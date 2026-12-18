"""MAE (U, pp) by model: per fold, overall, overall without 2020-2021, and per regional group."""
import csv
import sys
from collections import defaultdict
from pathlib import Path


def load(path):
    err = defaultdict(list)          # (model, fold, group, country, q) -> abs errors over seeds
    files = sorted(Path(path).glob("**/predictions.csv"))
    for r in (row for f in files for row in csv.DictReader(open(f))):
        if r["pred"] in ("nan", ""):
            continue
        err[(r["model"], int(r["fold"]), r["group"], r["country"], int(r["q"]))].append(abs(float(r["pred"]) - float(r["y"])))
    return {k: sum(v) / len(v) for k, v in err.items()}   # seed-averaged per window


def table(path, common=True):
    e = load(path)
    models = sorted({k[0] for k in e})
    windows = {k[1:] for k in e}
    if common:                        # score every model on windows all models predict (SARIMA can abstain)
        windows = {w for w in windows if all((m, *w) in e for m in models)}
    folds = sorted({w[0] for w in windows})
    groups = sorted({w[1] for w in windows})
    mean = lambda m, keep: (lambda v: sum(v) / len(v) if v else float("nan"))([e[(m, *w)] for w in windows if keep(w) and (m, *w) in e])
    head = ["model"] + [str(f) for f in folds] + ["all", "no 2020-21"] + groups
    rows = [[m] + [f"{mean(m, lambda w, f=f: w[0] == f):.3f}" for f in folds]
            + [f"{mean(m, lambda w: True):.3f}", f"{mean(m, lambda w: w[0] not in (2020, 2021)):.3f}"]
            + [f"{mean(m, lambda w, g=g: w[1] == g):.3f}" for g in groups] for m in models]
    rows.sort(key=lambda r: float(r[len(folds) + 1]))
    n = {f: sum(w[0] == f for w in windows) for f in folds}
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    out.append(f"\nWindows per fold: {n}; groups: { {g: sum(w[1] == g for w in windows) for g in groups} }")
    return "\n".join(out)


if __name__ == "__main__":
    print(table(sys.argv[1]))
