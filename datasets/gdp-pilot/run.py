"""One (arm, fold) job of the pilot: the frozen hybrid, the pooled ridge and the local linear model.

Arms: A no GDP (control only; the pilot reads the stored A predictions), B GDP up to the origin quarter,
C GDP lagged one quarter, D another economy's GDP (fixed permutation). Usage: python run.py OUT ARM YEAR
"""
import csv
import json
import sys
import time
import warnings
from pathlib import Path

import gdp  # noqa: I001  (puts mixed-panel on the path and disables bytecode there)
import numpy as np
import torch as t

import final as f
import mixed as m
import posthoc as ph
import seasonal as sz

warnings.filterwarnings("ignore", category=RuntimeWarning)          # empty GDP slices of masked economies
NAMES = {"pooled ridge + country effects, all inputs": "ridge", "local linear, per country": "local linear"}


def arm_series(arm):
    """economy -> growth series entering that economy's channel, and the lag in quarters."""
    if arm == "A":
        return None, 0
    s = gdp.series()
    if arm == "D":
        perm = gdp.derangement(s, seed=0)          # among the economies that have a series
        s = {c: s[perm[c]] for c in s}
    return s, int(arm == "C")


def prepare(arm):
    """sz.prepare() on the development panel, with the arm's GDP channel appended."""
    series, lag = arm_series(arm)
    load, samples = m.load, m.samples
    panel = {k: v for k, v in load().items() if k[1] < m.CUTOFF}
    if series is not None:
        panel = gdp.augment(panel, series, lag)
        m.samples = lambda p, features: samples(p, features + ("gdp",))
    m.load = lambda: panel
    try:
        d = sz.prepare()
    finally:
        m.load, m.samples = load, samples
    assert max(q for _, q in panel) < m.CUTOFF
    for i, (_, o) in enumerate(d["keys"]):
        assert all(o + h < m.CUTOFF or np.isnan(d["y"][i, j]) for j, h in enumerate(m.H))
    return panel, d


def hybrid(d, year):
    """final.evaluate's "final" predictions, without its Shapley, dropout and zero-start extras."""
    assert f.INIT
    s = f.setup(d, year)
    b = ph.tensors(d, s["ev"], s["stats"], d["y"])
    rows = []
    for seed in m.SEEDS:
        net, chosen = f.train(d, s, seed)
        with t.no_grad():
            f.emit(d, year, s, "final", seed, net.forward_all(*b[:7]).numpy(), chosen, rows)
    return rows


def comparators(panel, d, year):
    """mixed.evaluate's ridge and local linear rows (no networks; its SARIMA baseline is skipped)."""
    m.local_linear = gdp.local_linear
    m.sarima_h1 = lambda panel, d, ev: np.full(len(ev), np.nan)
    rows = m.evaluate(panel, d, year, kinds=())
    return [dict(fold=year, model=NAMES[r["model"]], seed=r["seed"], country=r["country"], group=r["group"],
                 origin=r["origin"], h=r["h"], y=r["y"], pred=r["pred"], epochs="")
            for r in rows if r["model"] in NAMES]


def main(out, arm, year):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    start = time.time()
    panel, d = prepare(arm)
    rows = comparators(panel, d, year)
    mid = time.time()
    rows += hybrid(d, year)
    assert all(r["origin"] + r["h"] < m.CUTOFF for r in rows)
    out.mkdir(parents=True)
    with open(out / "predictions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    end = time.time()
    (out / "run.json").write_text(json.dumps(dict(arm=arm, fold=year, seconds=round(end - start, 1),
                                                  seconds_hybrid=round(end - mid, 1), features=d["x"].shape[-1]),
                                             indent=1) + "\n")
    print(arm, year, f"{end - start:.1f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
