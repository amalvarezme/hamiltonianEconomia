"""Why the control failed: the unpatched committed mixed.local_linear against the stored rolling rows, no GDP."""
import csv
import json

import numpy as np

import gdp
from gdp import m

panel = {k: v for k, v in m.load().items() if k[1] < m.CUTOFF}
d = m.samples(panel, m.RATES + m.STRUCTURE + m.FLOWS)
out, pooled = {}, []
for year in m.FOLDS:
    path = gdp.PANEL / f"Results/rolling/{year}/predictions.csv"
    stored = {(r["country"], int(r["origin"]), int(r["h"])): r for r in csv.DictReader(open(path))
              if r["model"] == "local linear, per country"}
    tr = np.array([k for k in range(len(d["y"])) if d["keys"][k][1] + 1 < 4 * year])
    ev = np.array([k for k, (_, o) in enumerate(d["keys"]) if any(4 * year <= o + h < 4 * year + 4 for h in m.H)])
    y = d["y"].copy()
    y[np.array([[o + h >= 4 * year for h in m.H] for _, o in d["keys"]])] = np.nan
    pred = gdp.FROZEN_LOCAL_LINEAR(dict(d, y=y), tr, ev)          # exactly as mixed.evaluate calls it
    pos = {d["keys"][k]: i for i, k in enumerate(ev)}
    cells = [(c, o, h, float(r["pred"]), pred[pos[c, o]][h - 1] + d["base"][ev[pos[c, o]]], float(r["y"]))
             for (c, o, h), r in stored.items() if r["pred"] != ""]
    both = [x for x in cells if not np.isnan(x[4])]
    out[year] = dict(stored=len(cells), committed_blank=len(cells) - len(both),
                     differ_over_0001=sum(bool(abs(x[3] - x[4]) > .001) for x in both),
                     max_abs=round(float(max(abs(x[3] - x[4]) for x in both)), 4),
                     code_hash_stored=json.loads((path.parent / "run.json").read_text())["code"]["mixed.py"][:12])
    pooled += [(year, x) for x in both]
print(json.dumps(out))
mae = {f"h{h}": dict(stored=round(float(np.mean([abs(x[3] - x[5]) for yr, x in pooled if x[2] == h and yr not in (2020, 2021)])), 4),
                     committed=round(float(np.mean([abs(x[4] - x[5]) for yr, x in pooled if x[2] == h and yr not in (2020, 2021)])), 4))
       for h in m.H}
print("MAE without folds 2020-21, common cells", json.dumps(mae))
(gdp.HERE / "Results/local_linear_diagnosis.json").write_text(json.dumps(dict(folds=out, mae=mae), indent=1) + "\n")
