"""MAE (pp) of the ILOSTAT rate by model and horizon, per group, with and without 2020-2021.
Each (country, origin, h) is seed-averaged; models are compared on the cells every listed model predicts."""
import csv
import sys
from collections import defaultdict
from pathlib import Path


def table(path, by="h", drop_covid=False, common=True):
    err = defaultdict(list)
    files = sorted(Path(path).glob("**/predictions.csv"))
    for f in files:
        for r in csv.DictReader(open(f)):
            if r["pred"] == "" or (drop_covid and int(r["fold"]) in (2020, 2021)):
                continue
            err[(r["model"], r["country"], int(r["origin"]), int(r["h"]), r["group"])].append(abs(float(r["pred"]) - float(r["y"])))
    e = {k: sum(v) / len(v) for k, v in err.items()}
    models = sorted({k[0] for k in e})
    cells = {k[1:] for k in e}
    if common:
        cells = {c for c in cells if all((m, *c) in e for m in models if "SARIMA" not in m)}
    cols = sorted({c[2] for c in cells}) if by == "h" else sorted({c[3] for c in cells})
    pos = 2 if by == "h" else 3
    lines = [f"| model | " + " | ".join(f"{by}={c}" if by == "h" else str(c) for c in cols) + " | all |", "|---" * (len(cols) + 2) + "|"]
    rows = []
    for m in models:
        vals = []
        for c in cols:
            v = [e[(m, *cell)] for cell in cells if cell[pos] == c and (m, *cell) in e]
            vals.append(sum(v) / len(v) if v else float("nan"))
        allv = [e[(m, *cell)] for cell in cells if (m, *cell) in e]
        rows.append((sum(allv) / len(allv) if allv else float("nan"), m, vals))
    for a, m, vals in sorted(rows):
        lines.append(f"| {m} | " + " | ".join(f"{v:.3f}" for v in vals) + f" | {a:.3f} |")
    n = {c: sum(cell[pos] == c for cell in cells) for c in cols}
    return "\n".join(lines) + f"\n\ncells per column: {n}"


if __name__ == "__main__":
    for drop in (False, True):
        print("== without 2020-21" if drop else "== all folds")
        print(table(sys.argv[1], drop_covid=drop))
        print(table(sys.argv[1], by="group", drop_covid=drop))
