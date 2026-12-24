"""Development data of the flow-model pilot: ILOSTAT rates and Eurostat linked tables dated before 2023.

Rows dated 2023Q1 or later are dropped on their date, before any value is parsed. mixed.load() and
releases.load() read whole files, so neither is called on the raw files: the panel is filtered here and the
flow cells are filtered into a temporary file that releases.load() then validates as it does for the panel.
Nothing in datasets/mixed-panel is written (bytecode caching is off).
"""
import csv
import gzip
import os
import sys
import tempfile
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per process
    os.environ[_v] = "1"
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MIXED = ROOT / "datasets/mixed-panel"
sys.path[1:1] = [str(MIXED), str(ROOT / "implementations/unemployment-forecast/src")]
from Unemployment_Forecast import releases  # noqa: E402
from sources import COUNTRIES, GROUP  # noqa: E402,F401

CUTOFF = 2023 * 4                       # quarter index year*4 + q-1: 2023Q1 is the first excluded quarter
FOLDS = tuple(range(2012, 2023))
H = (1, 2, 3, 4)


def check_target(q):
    assert q < CUTOFF, f"target {q // 4}Q{q % 4 + 1} is held out"
    return q


def read_rates(path=MIXED / "panel.csv"):
    """{(country, quarter): (ILOSTAT 15+ unemployment rate in percent, break flag)}."""
    out = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            q = int(r["quarter"])
            if q >= CUTOFF:
                continue
            if r["une15"] != "":
                out[r["country"], q] = float(r["une15"]), int(r["brk"])
    return out


def read_flows(path=releases.SOURCE):
    """{(country, quarter): complete unflagged 3x3 E/U/I table, rows = origin} (releases.load rules)."""
    with tempfile.TemporaryDirectory() as tmp:
        kept = Path(tmp) / "cells.csv.gz"
        with gzip.open(path, "rt", encoding="utf-8", newline="") as src, gzip.open(kept, "wt", encoding="utf-8", newline="") as dst:
            rows = csv.reader(src)
            w = csv.writer(dst)
            head = next(rows)
            w.writerow(head)
            i, f = head.index("period"), head.index("frequency")
            w.writerows(r for r in rows if r[f] == "Q" and int(r[i][:4]) < CUTOFF // 4)
        clean, _ = releases.load(kept)
    return clean


def load():
    rates, flows = read_rates(), {k: v for k, v in read_flows().items() if k[0] in COUNTRIES}
    for _, q in list(rates) + list(flows):
        check_target(q)
    return rates, flows
