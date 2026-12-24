"""Coverage gate of DESIGN.md: economies and folds with at least 16 quarters of flows before the fold year.

Usage: <venv python> coverage.py   (writes Results/coverage.csv; exits 1 when the gate fails)
"""
import csv
import sys

import data

MIN_QUARTERS, MIN_ECONOMIES, MIN_FOLDS = 16, 10, 4


def quarters_before(flows):
    out = {}
    for c in sorted({c for c, _ in flows}):
        for y in data.FOLDS:
            out[c, y] = sum(cc == c and q < 4 * y for cc, q in flows)
    return out


def admitted(flows):
    return {k for k, n in quarters_before(flows).items() if n >= MIN_QUARTERS}


def main():
    _, flows = data.load()
    n, adm = quarters_before(flows), admitted(flows)
    economies = sorted({c for c, _ in n})
    (data.HERE / "Results").mkdir(exist_ok=True)
    with open(data.HERE / "Results/coverage.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["country", *data.FOLDS])
        w.writerows([c, *(n[c, y] for y in data.FOLDS)] for c in economies)
    print("economy " + " ".join(map(str, data.FOLDS)))
    for c in economies:
        print(c, "    " + " ".join(f"{n[c, y]:3d}{'*' if (c, y) in adm else ' '}" for y in data.FOLDS))
    per_fold = {y: sum((c, y) in adm for c in economies) for y in data.FOLDS}
    any_fold = {c for c, _ in adm}
    folds = [y for y in data.FOLDS if per_fold[y]]
    full = [y for y in data.FOLDS if per_fold[y] >= MIN_ECONOMIES]
    print("economies per fold:", per_fold)
    print(f"economies admitted in some fold: {len(any_fold)}; folds with any: {len(folds)}; folds with >= {MIN_ECONOMIES}: {full}")
    print("panel economies without any usable table before 2023:", sorted(set(data.COUNTRIES) - set(economies)))
    ok = len(any_fold) >= MIN_ECONOMIES and len(folds) >= MIN_FOLDS
    print("gate:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(not main())
