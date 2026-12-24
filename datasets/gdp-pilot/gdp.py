"""GDP pilot helpers (DESIGN.md). The frozen pipeline of datasets/mixed-panel is imported, never edited."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent / "mixed-panel"
sys.dont_write_bytecode = True                       # never write into mixed-panel
sys.path.insert(0, str(PANEL))
import numpy as np  # noqa: E402

import mixed as m  # noqa: E402
from download import LATAM, S_ADJ, UNITS, WB  # noqa: E402

FROZEN_LOCAL_LINEAR = m.local_linear


G = len(m.RATES + m.STRUCTURE + m.FLOWS)          # position of the GDP channel, before the three flags
LL_LAGS = 4                                       # the local linear model reads GDP over its own four lags


def quarter(text):
    year, q = text.replace("-", "").split("Q")
    return int(year) * 4 + int(q) - 1


def pick(j):
    """(adjustment, unit, {quarter: level}) from one economy's JSON-stat reply, or None without data:
    the first adjustment in S_ADJ with data, then its unit with most quarters (ties: order of UNITS)."""
    ids, size = j["id"], j["size"]
    cats = {d: j["dimension"][d]["category"]["index"] for d in ids}

    def cell(**at):
        i = 0
        for d, n in zip(ids, size):
            i = i * n + (cats[d][at[d]] if d in at else 0)
        return j["value"].get(str(i))
    for a in S_ADJ:
        found = []
        for u in UNITS:
            if a in cats["s_adj"] and u in cats["unit"]:
                lv = cut({quarter(p): cell(s_adj=a, unit=u, time=p) for p in cats["time"]})
                found.append((u, {q: v for q, v in sorted(lv.items()) if v is not None}))
        if any(lv for _, lv in found):
            u, lv = max(found, key=lambda x: len(x[1]))
            return a, u, lv
    return None


def levels():
    """economy -> dict(source, adjustment, unit, levels) from raw/, checksums verified."""
    items = json.loads((HERE / "raw/manifest.json").read_text())["sources"]
    for i in items:
        if "sha256" in i:
            assert hashlib.sha256((HERE / "raw" / i["file"]).read_bytes()).hexdigest() == i["sha256"], i["file"]
    out = {}
    for i in items:
        if i["provider"] == "eurostat" and "sha256" in i:
            found = pick(json.loads((HERE / "raw" / i["file"]).read_text()))
            if found:
                out[Path(i["file"]).stem] = dict(source="Eurostat namq_10_gdp", adjustment=found[0], unit=found[1],
                                                 levels=found[2])
    for ind in WB:                                  # first indicator with data wins, per economy
        path = HERE / f"raw/worldbank/{ind}.json"
        if not path.exists():
            continue
        rows = json.loads(path.read_text())[1]
        for c in LATAM:
            lv = cut({quarter(r["date"]): r["value"] for r in rows
                      if r["country"]["id"] == c and r["value"] is not None})
            if lv and c not in out:
                out[c] = dict(source="World Bank GEM", adjustment="SA", unit=ind, levels=dict(sorted(lv.items())))
    return out


def series():
    return {c: growth(v["levels"]) for c, v in levels().items()}


def channel():
    return G


def cut(levels):
    """Drop every quarter from 2023Q1 on."""
    return {q: v for q, v in levels.items() if q < m.CUTOFF}


def growth(levels):
    """Four-quarter log growth of the level, times 100."""
    return {q: float(100 * np.log(v / levels[q - 4])) for q, v in levels.items() if q - 4 in levels}


def derangement(names, seed=0):
    """One permutation of the names without fixed points: redraw until none is left."""
    names = sorted(names)
    rng = np.random.default_rng(seed)
    while True:
        p = rng.permutation(len(names))
        if (p != np.arange(len(names))).all():
            return {names[i]: names[j] for i, j in enumerate(p)}


def augment(panel, series, lag=0):
    """A copy of the panel whose quarter k carries the growth of quarter k - lag (NaN where unknown)."""
    assert all(q < m.CUTOFF for s in series.values() for q in s)
    return {(c, q): dict(row, gdp=series.get(c, {}).get(q - lag, np.nan)) for (c, q), row in panel.items()}


def samples(panel):
    return m.samples(panel, m.RATES + m.STRUCTURE + m.FLOWS + ("gdp",))


def local_linear(d, tr, ev):
    """m.local_linear plus the standardized GDP channel over the same four lags; missing values enter as 0."""
    if d["x"].shape[-1] == G + 3:                                  # arm A: no GDP column
        return FROZEN_LOCAL_LINEAR(d, tr, ev)
    out = np.full((len(ev), len(m.H)), np.nan)
    for c in set(d["country"][ev]):
        own = tr[d["country"][tr] == c]
        rows = ev[d["country"][ev] == c]
        if len(own) < 12:
            continue
        stats = m.fit_stats(d, own)

        def F(idx):
            z = m.design(d, idx, stats)[0]
            return np.concatenate([np.ones((len(idx), 1)), z[:, -LL_LAGS:, 0], d["season"][idx][:, 1:],
                                   z[:, -LL_LAGS:, G]], 1)
        A = F(own)
        W = np.full((A.shape[1], len(m.H)), np.nan)
        for j in range(len(m.H)):
            ok = ~np.isnan(d["y"][own, j])
            if ok.sum() < 8:
                continue
            pen = np.sqrt(1e-2 * ok.sum()) * np.diag(np.r_[0, np.ones(A.shape[1] - 1)])
            W[:, j] = np.linalg.lstsq(np.vstack([A[ok], pen]), np.r_[d["y"][own][ok, j], np.zeros(len(pen))], rcond=None)[0]
        out[np.searchsorted(ev, rows)] = F(rows) @ W
    return out


def decide(upper, mae):
    """DESIGN.md decision rule. upper[arm, h, unit]: one-sided 95% bound of arm - A; mae[arm, h]."""
    lines = {}
    for h in (1, 4):
        for a in "BC":
            for u in ("quarter", "economy"):
                lines[f"h={h}: {a}-A upper bound < 0, {u} bootstrap"] = bool(upper[a, h, u] < 0)
        lines[f"h={h}: B beats placebo D (point MAE)"] = bool(mae["B", h] < mae["D", h])
    for h in (1, 2, 3, 4):
        for a in "BC":
            lines[f"h={h}: {a} worsens A by at most 0.01 pp"] = bool(mae[a, h] - mae["A", h] <= .01)
    passes = {h: all(v for k, v in lines.items() if k.startswith(f"h={h}: ") and "worsens" not in k) for h in (1, 4)}
    no_worse = all(v for k, v in lines.items() if "worsens" in k)
    return dict(lines=lines, passes=passes, no_horizon_worse=no_worse, worth=bool(any(passes.values()) and no_worse))
