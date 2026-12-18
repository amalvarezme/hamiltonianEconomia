"""Do Eurostat linked flows inform the ILOSTAT target? Level gap and co-movement of quarterly
changes, per country, quarters before 2023 only. Usage: <venv python> control.py"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "implementations/unemployment-forecast/src"))
from Unemployment_Forecast import releases  # noqa: E402

CUTOFF = 2023 * 4


def main():
    clean, _ = releases.load(releases.SOURCE)
    official = {(r["country"], int(r["quarter"])): float(r["une15"]) for r in csv.DictReader(open(HERE / "panel.csv"))
                if int(r["quarter"]) < CUTOFF and r["une15"] != "" and r["brk"] == "0"}
    linked = {k: float(releases.linked_rates(torch.tensor(v))[2]) for k, v in clean.items() if k[1] < CUTOFF}
    out = {}
    for c in sorted({k[0] for k in linked if k in official}):
        qs = sorted(q for (cc, q) in linked if cc == c and (c, q) in official)
        pairs = [(linked[c, q] - linked[c, q - 1], official[c, q] - official[c, q - 1]) for q in qs
                 if (c, q - 1) in linked and (c, q - 1) in official]
        if len(pairs) < 8:
            continue
        a, b = np.array(pairs).T
        out[c] = dict(quarters=len(qs), changes=len(pairs), corr=round(float(np.corrcoef(a, b)[0, 1]), 3),
                      gap=round(float(np.mean([linked[c, q] - official[c, q] for q in qs])), 3),
                      same_sign=round(float(np.mean(np.sign(a) == np.sign(b))), 3))
    (HERE / "control.json").write_text(json.dumps(out, indent=1) + "\n")
    corr = [v["corr"] for v in out.values()]
    print(f"{len(out)} countries; median corr of quarterly changes {np.median(corr):.2f} "
          f"(min {min(corr):.2f}, max {max(corr):.2f}); median same-sign {np.median([v['same_sign'] for v in out.values()]):.2f}")
    for c, v in out.items():
        print(c, v)


if __name__ == "__main__":
    main()
