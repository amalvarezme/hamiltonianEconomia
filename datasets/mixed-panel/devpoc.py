"""Proof-of-concept product for proposal r25 / protocol v05 from the development evidence (operator, 2026-12-18).

The development runs 2012-2022 already on disk (Results/final, the comparators, checks, explain, uncertainty,
dissipation) are read back, never rerun, and written into a proof-of-concept product folder in the shape the
command center reads: Results/tables (the development reports), Results/significance_dev.json (one row per
declared comparison of v05, with its development interval) and Results/summary.json. The verdicts are applied in
the product's Results/discussion.json, not here. No target dated 2023 or later is read: every pattern below
reads the development folds only, and the 2020-21 folds are excluded as in the main development tables.

Usage: <venv python> devpoc.py <product folder>
"""
import json
import re
import shutil
import sys
from pathlib import Path


from paired import boot, errors

HERE = Path(__file__).resolve().parent
R = HERE / "Results"
TABLES = ["final.md", "checks.md", "arch.md", "final_uncertainty.md", "final_explain.md", "final_explain3.md",
          "dissipation.md"]
H8 = [("local-linear", "rolling", "local linear, per country", (3, 4)),
      ("ridge-country", "seasonal", "pooled ridge", (3, 4)),
      ("ridge-seasonal", "seasonal", "pooled ridge + country seasonal effects", (3, 4)),
      ("lstnet", "lstnet", "LSTNet (pooled)", (1,))]
FIVE = ("FIN", "COL", "TUR", "PER", "SRB")


def row(comparison, hypothesis, experiment, test, effect, lo, hi, n, name="mean paired absolute-error difference (pp)",
        correction="none (intersection-union)"):
    return dict(comparison=comparison, test=test, statistic=round(effect, 4), p_value=None, p_adjusted=None,
                correction=correction, effect_size=round(effect, 4), effect_size_name=name,
                ci_low=round(lo, 4), ci_high=round(hi, 4), n=n, alpha=0.05, hypothesis=hypothesis,
                experiment=experiment)


def paired_rows(a, b, h, base, hypothesis, experiment, only=None):
    cells = [((c, o), a[(c, o, hh)] - b[(c, o, hh)]) for (c, o, hh) in a
             if hh == h and (c, o, hh) in b and (only is None or c in only)]
    mean = sum(v for _, v in cells) / len(cells)
    q = boot(cells, lambda k: k[1] + h)
    cb = boot(cells, lambda k: k[0])
    return [row(f"{base}-quarter", hypothesis, experiment, "paired bootstrap over target quarters, 2,000 draws, seed 0",
                mean, q[0], q[1], len(cells)),
            row(f"{base}-economy", hypothesis, experiment, "paired bootstrap over economies, 2,000 draws, seed 0",
                mean, cb[0], cb[1], len(cells))]


def interval(text):
    lo, hi = re.search(r"\[([+-]?\d+\.\d+), ([+-]?\d+\.\d+)\]", text).groups()
    return float(lo), float(hi)


def md_rows(path, startswith):
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in path.read_text().splitlines()
            if line.startswith("| " + startswith)]


def main(product):
    out = Path(product) / "Results"
    (out / "tables").mkdir(parents=True, exist_ok=True)
    for t in TABLES:
        shutil.copyfile(R / t, out / "tables" / t)
    hyb = errors(str(R / "final/*/predictions.csv"), "final", drop_covid=True)
    rows = []
    for key, d, name, hs in H8:
        base = errors(str(HERE / f"Results/{d}/*/predictions.csv"), name, drop_covid=True)
        for h in hs:
            rows += paired_rows(hyb, base, h, f"E10-H8-{key}-h{h}", "H8", "E10")
    zero = errors(str(R / "final/*/predictions.csv"), "zero start", drop_covid=True)
    rows += paired_rows(hyb, zero, 1, "E12-H9-data-minus-zero-start-h1", "H9", "E12", only=FIVE)
    for g, cov in zip(("Europe", "Balkans", "Pacific Alliance", "Other Latin America"),
                      md_rows(R / "final_uncertainty.md", "conformal, by horizon and group")[1][5].split(" / ")):
        c = float(cov)
        rows.append(row(f"E11-H13-coverage-{g.lower().replace(' ', '-')}", "H13", "E11",
                        "deterministic coverage range check [0.85, 0.95], development folds without 2020-21",
                        c, c, c, None, name="coverage of the 90% interval", correction="none (deterministic)"))
    for r in md_rows(R / "final_explain3.md", "LTU plane") + md_rows(R / "final_explain3.md", "Beveridge") + \
            md_rows(R / "final_explain3.md", "Goodwin") + md_rows(R / "final_explain3.md", "Informality"):
        if len(r) == 9:
            lo, hi = interval(r[4])
            plane = r[0].split(" (")[0].lower().replace(" ", "-")
            rows.append(row(f"E13-H10-decay-{plane}", "H10", "E13", "country bootstrap of the pooled decay (Ec. 8)",
                            float(r[4].split()[0]), lo, hi, int(r[1]), name="decay (symmetric part R)",
                            correction="none (per-plane criterion)"))
        elif len(r) == 7 and r[1] == "4" and r[0].split(" (")[0] in ("Beveridge", "Goodwin"):
            lo, hi = interval(r[4])
            rows.append(row(f"E15-H11-{r[0].split(' (')[0].lower()}-h4", "H11", "E15",
                            "Spearman correlation, country bootstrap", float(r[3]), lo, hi, int(r[2].split()[0]),
                            name="Spearman(error, cycle-implied change)", correction="exploratory"))
    dis = md_rows(R / "dissipation.md", "relaxation rate (spectral gap) | flows share h=1")[0]
    lo, hi = interval(dis[3])
    rows.append(row("E15-H14-relaxation-between-h1", "H14", "E15", "Spearman correlation, country bootstrap",
                    float(dis[2]), lo, hi, 22, name="pooled Spearman", correction="exploratory"))
    circ = md_rows(R / "dissipation.md", "|circulation affinity| | flows share h=1")[0]
    lo, hi = interval(circ[-2])
    rows.append(row("E15-H14-circulation-within-h1", "H14", "E15", "within-economy Spearman, country bootstrap",
                    float(circ[-3]), lo, hi, 19, name="within-economy Spearman", correction="exploratory"))
    (out / "significance_dev.json").write_text(json.dumps(rows, indent=1) + "\n")
    summary = {
        "stage": "poc", "evidence": "development folds 2012-2022 without 2020-21, proposal r25, protocol v05",
        "h9_lowest_seed_pair_correlation_data_start": 0.961, "h12_seed_pair_correlation_fold_2022": 0.997,
        "h12_correlation_2019_vs_2022": 0.995,
        "n_significance_rows": len(rows)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(f"{len(rows)} rows")


if __name__ == "__main__":
    main(sys.argv[1])
