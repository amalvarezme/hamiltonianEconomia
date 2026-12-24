"""Forecasts of the flow model for every admitted economy and fold (DESIGN.md), development targets only.

Row format of the stored predictions in datasets/mixed-panel, so that paired.errors reads both. A target is
listed when the economy is admitted in its fold and no survey break falls between origin and target; the
prediction is blank when the model cannot be formed. Usage: <venv python> run.py OUT
"""
import csv
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

import coverage
import data
import flow


def rows(rates, flows):
    for c, year in sorted(coverage.admitted(flows), key=lambda k: (k[1], k[0])):
        for o in range(4 * year - max(data.H), 4 * year + 4 - min(data.H)):
            if (c, o) not in rates:
                continue
            pred = {kind: flow.forecast(rates, flows, c, o, kind) for kind in flow.INFLOW}
            for h in data.H:
                q = o + h
                if q // 4 != year or (c, q) not in rates or any(rates.get((c, k), (0, 0))[1] for k in range(o + 1, q + 1)):
                    continue
                data.check_target(q)
                for kind, p in pred.items():
                    yield dict(fold=year, model=flow.NAMES[kind], seed=0, country=c, group=data.GROUP[c], origin=o, h=h,
                               y=round(rates[c, q][0], 4), pred=round(p[h - 1], 4) if np.isfinite(p[h - 1]) else "")


def main(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    start = time.time()
    table = list(rows(*data.load()))
    for y in sorted({r["fold"] for r in table}):
        (out / str(y)).mkdir(parents=True)
        with open(out / str(y) / "predictions.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(table[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in table if r["fold"] == y)
    sha = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(data.HERE.glob("*.py"))}
    blank = Counter(r["country"] for r in table if r["pred"] == "" and r["model"] == flow.NAMES["solved"])
    seconds = round(time.time() - start, 1)
    (out / "run.json").write_text(json.dumps(dict(seconds=seconds, rows=len(table), blank=blank, code=sha), indent=1) + "\n")
    print(f"{len(table) // 2} cells per variant in {seconds} s; without a forecast (declared model): {dict(blank)}")


if __name__ == "__main__":
    main(sys.argv[1])
