"""Flow model after Barnichon and Garda (2016), European Economic Review 84:165-183. Not their model.

Page and equation numbers are the article's; REPLICATION.md lists every departure. Structure checked against
the authors' EViews programs (doi 10.17632/c3y8xskp76.1, CC BY-NC 3.0), which are not vendored here.
Rates are per quarter, so the step of eqs. (2) and (7) has length one. Unemployment enters as a share.
"""
import numpy as np
from scipy.optimize import brentq

import data

WINDOW = 40                              # p. 168-169: VAR "over a ten-year rolling window"
INFLOW = ("solved", "linked")            # p. 171 accounting equation (declared model); linked E-to-U rate (sensitivity)
NAMES = {"solved": "flow model", "linked": "flow model, linked inflow"}


def exit_probability(table):
    """Footnote 10, p. 171: exits to a job plus exits to inactivity that end in a job rather than unemployment."""
    p = table / table.sum(1, keepdims=True)                             # rows and columns E, U, I
    return p[1, 0] + p[1, 2] * p[2, 0] / (p[2, 0] + p[2, 1])


def entry_probability(table):
    """The mirror of footnote 10 for employment to unemployment (not in the article; sensitivity only)."""
    p = table / table.sum(1, keepdims=True)
    return p[0, 1] + p[0, 2] * p[2, 1] / (p[2, 0] + p[2, 1])


def hazard(probability):
    """f = -ln(1 - F) / d, p. 170, with d = 1 quarter."""
    return -np.log1p(-probability)


def step(u, s, f):
    """Eqs. (2)-(4) at tau = 1, and eqs. (7)-(9) when s and f are forecasts."""
    beta = -np.expm1(-(s + f))
    return beta * s / (s + f) + (1 - beta) * u


def inflow(f, u0, u1):
    """The s that makes eq. (2) carry u0 into u1 given f: the accounting equation of p. 171 in rates.

    NaN when the rate fell faster than the outflow alone allows (no positive inflow exists).
    """
    if not np.isfinite([f, u0, u1]).all() or u1 <= u0 * np.exp(-f) or u1 >= 1:
        return np.nan
    return brentq(lambda s: step(u0, s, f) - u1, 0., 100., xtol=1e-14, rtol=1e-13)


def history(rates, flows, c, o, kind):
    """Rows [ln f, ln s, d ln u] of eq. (5) for quarters up to the origin o; NaN where not observed.

    Only the window and its lag are read. A break in the rate voids the transition into that quarter.
    """
    out = np.full((WINDOW + 1, 3), np.nan)
    for i, q in enumerate(range(o - WINDOW, o + 1)):
        table, now, before = flows.get((c, q)), rates.get((c, q)), rates.get((c, q - 1))
        if table is not None:
            F = exit_probability(table)
            if 0 < F < 1:
                out[i, 0] = np.log(hazard(F))
            S = entry_probability(table)
            if kind == "linked" and 0 < S < 1:
                out[i, 1] = np.log(hazard(S))
        if now and before and not now[1] and now[0] > 0 and before[0] > 0:
            out[i, 2] = np.log(now[0] / before[0])
            if kind == "solved" and np.isfinite(out[i, 0]):
                out[i, 1] = np.log(inflow(np.exp(out[i, 0]), before[0] / 100, now[0] / 100))
    return out


def fit_var(y, x):
    """Eq. (6) with one lag by least squares: y_t on [deterministic terms x_t, y_{t-1}]. None if not estimable."""
    Z = np.hstack([x[1:], y[:-1]])
    ok = np.isfinite(y[1:]).all(1) & np.isfinite(Z).all(1)
    if ok.sum() <= Z.shape[1] or np.linalg.matrix_rank(Z[ok]) < Z.shape[1]:
        return None
    return np.linalg.lstsq(Z[ok], y[1:][ok], rcond=None)[0].T            # [variables, terms]


def iterate(B, last, x_future):
    """The VAR's dynamic forecast, one row per future quarter."""
    path = []
    for x in x_future:
        last = B @ np.r_[x, last]
        path.append(last)
    return np.array(path)


def law_of_motion(u, s, f):
    """Second stage, eq. (7): iterate the step from the last observed rate over forecast hazards."""
    out = []
    for sj, fj in zip(s, f):
        u = step(u, sj, fj)
        out.append(u)
    return np.array(out)


def forecast(rates, flows, c, o, kind="solved"):
    """Unemployment rate in percent at o+1..o+4 from data dated o or earlier; NaN when it cannot be formed."""
    y = history(rates, flows, c, o, kind)
    season = np.eye(4)
    x = season[[q % 4 for q in range(o - WINDOW, o + 1)]]
    B = fit_var(y, x) if np.isfinite(y[-1]).all() else None
    if B is None:
        return np.full(len(data.H), np.nan)
    path = iterate(B, y[-1], season[[(o + h) % 4 for h in data.H]])
    return 100 * law_of_motion(rates[c, o][0] / 100, np.exp(path[:, 1]), np.exp(path[:, 0]))
