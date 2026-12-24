"""Control: fold 2016 without GDP through run.py must reproduce the stored predictions within 0.001 pp."""
import json
import sys

import gdp
from pilot_summary import read

STORED = (("final", "final", "final"), ("ridge", "rolling", "pooled ridge + country effects, all inputs"),
          ("local linear", "rolling", "local linear, per country"))


def main():
    result, ok = {}, True
    for mine, folder, theirs in STORED:
        a = read(gdp.HERE / "Results/control/2016/predictions.csv", mine)
        b = read(gdp.PANEL / f"Results/{folder}/2016/predictions.csv", theirs)
        same = a.keys() == b.keys() and bool(a)
        dy = max(abs(a[k][0] - b[k][0]) for k in a.keys() & b.keys())
        dp = max(abs(a[k][1] - b[k][1]) for k in a.keys() & b.keys())
        result[mine] = dict(rows=len(a), stored=len(b), same_cells=same, max_abs_dy=dy, max_abs_dpred=dp)
        ok &= same and dp <= .001 and dy <= .001
    result["reproduces"] = bool(ok)
    (gdp.HERE / "Results/control.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
