"""Check the core against the authors' own data and their published Table 3 (p. 173), development only.

The authors' programs are EViews, so they cannot run here; flow.fit_var, flow.iterate and flow.law_of_motion
are run on their series with their settings instead: one intercept, monthly hazards (so the step is
3 (s + f)), and the VAR(1) and window of each program (61 quarters France, 85 UK, 48 Germany, whose program
has ln u in levels where Table B2 says d ln u). The article states a ten-year window: both are printed.
Evaluation: origins from 1992Q1 (Germany 1995Q4), targets up to 2011Q4.
The data are CC BY-NC 3.0 (doi 10.17632/c3y8xskp76.1) and stay outside this repository.
Usage: <venv python> -I parity.py DIR   (DIR: data_es_fra_uk_ger.xls and data_japan.xls saved as one CSV per sheet)
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import flow  # noqa: E402

STEPS = (1, 2, 3, 4, 5, 9)                                            # the article's t+0, t+1, ..., t+4, t+8
CASES = {   # sheet, outflow, inflow, rate in the VAR, other variables (d ln), first origin, program window, Table 3 row "FbF"
    "France": ("data_es_fra_uk_ger-France.csv", "f<12", "s12", "dlog", ("gdp",), (1992, 1), 61, (.19, .35, .51, .68, .83, 1.23)),
    "UK": ("data_es_fra_uk_ger-UK_2.csv", "f<6", "s6", "dlog", ("v", "gdp", "uiclaims2"), (1992, 1), 85, (.16, .29, .43, .59, .77, 1.47)),
    "Germany": ("data_es_fra_uk_ger-Germany.csv", "f12", "s12", "log", ("gdp", "v", "uiclaims"), (1995, 4), 48, (.13, .33, .56, .76, .94, 1.64)),
}


def column(rows, name):
    return np.array([float(r[name]) if r[name].strip() else np.nan for r in rows])


def main(folder):
    for name, (file, fc, sc, rate, extra, start, own, published) in CASES.items():
        rows = [r for r in csv.DictReader(open(Path(folder) / file)) if r[""].strip()]
        quarter = [int(r[""][6:]) * 4 + (int(r[""][:2]) - 1) // 3 for r in rows]
        keep = [i for i, q in enumerate(quarter) if q < 2012 * 4]
        rows, quarter = [rows[i] for i in keep], np.array(quarter)[keep]
        assert (np.diff(quarter) == 1).all()
        u, f, s = column(rows, "ur"), 3 * column(rows, fc), 3 * column(rows, sc)
        solved = np.array([np.nan] + [flow.inflow(f[i], u[i - 1], u[i]) for i in range(1, len(u))])
        ok = np.isfinite(solved) & np.isfinite(s)
        print(f"{name}: inflow() against the authors' {sc}: n={ok.sum()} median relative gap "
              f"{np.median(abs(solved[ok] / s[ok] - 1)):.1e}, 95th percentile {np.quantile(abs(solved[ok] / s[ok] - 1), .95):.1e}")
        dln = lambda x: np.r_[np.nan, np.diff(np.log(x))]
        y = np.column_stack([np.log(f), np.log(s), dln(u) if rate == "dlog" else np.log(u), *(dln(column(rows, e)) for e in extra)])
        one = np.ones((len(y), 1))
        print("   window " + " ".join(f"t+{h - 1:<4d}" for h in STEPS))
        for window in (own, flow.WINDOW):
            err = {h: [] for h in STEPS}
            for i in range(int(np.flatnonzero(quarter == start[0] * 4 + start[1] - 1)[0]), len(y) - 1):
                w = slice(max(i - window, 0), i + 1)
                B = flow.fit_var(y[w], one[w])
                path = flow.iterate(B, y[i], one[:9])
                p = flow.law_of_motion(u[i], np.exp(path[:, 1]), np.exp(path[:, 0]))
                for h in STEPS:
                    if i + h < len(y):
                        err[h].append(100 * (p[h - 1] - u[i + h]))
            print(f"   {window:6d} " + " ".join(f"{np.sqrt(np.mean(np.square(err[h]))):.2f}  " for h in STEPS))
        print("   Table 3 " + " ".join(f"{v:.2f}  " for v in published)[:-1])


if __name__ == "__main__":
    main(sys.argv[1])
