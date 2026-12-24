# Flow model after Barnichon and Garda (2016)

Source: R. Barnichon and P. Garda, Forecasting unemployment across countries: The ins and outs, European Economic
Review 84:165-183, doi 10.1016/j.euroecorev.2015.10.006 (open full text read 2026-12-23; page numbers are the
article's). This is a comparator after their method, never their model. The choices below were written before any
pilot forecast was scored.

## Code search (2026-12-23)

| Place | Answer |
|---|---|
| Article: footnotes, data section, appendix C | supplementary data mentioned, no code link |
| Web search, title with "replication code data github matlab" | Mendeley Data, "Data for: Forecasting unemployment across countries", doi 10.17632/c3y8xskp76.1; no GitHub repository in the results |
| Mendeley Data, version 1 (2016-12-09) | `forecastur_oecd.zip`, 955,056 bytes, sha256 `aedb56a47cccc02f2fe8fa3dc5292798df530b765f37a349a9c493115ccbebc8`: data, EViews programs (`*.prg`), MATLAB scripts for tests and figures |

License: CC BY-NC 3.0 (attribution, non-commercial). Route: **reimplementation from the text, checked against the
authors' programs and data**. The programs need EViews, which is not available here, and read their own sheets, so
they cannot be adopted as a dependency. Neither the programs nor the data are copied into this public repository.

## Equations

| Article | Code here | Authors' programs | Verdict |
|---|---|---|---|
| Eq. (1)-(4), p. 167: law of motion, steady state s/(s+f), beta = 1 - exp(-tau(s+f)) | `flow.step`, tau = 1, quarterly hazards | `fra.prg`: 1 - exp(-3(s+f)), monthly hazards over a quarter | match |
| Eq. (5), p. 168: y = (ln s, ln f, d ln u, d ln v, d ln gdp, ...) | `flow.history`: ln f, ln s, d ln u | `fra.prg`: ln f, ln s, d ln u, d ln gdp | deviation: leading indicators absent |
| Eq. (6), p. 168: VAR(n), least squares | `flow.fit_var`, n = 1 | `var.ls 1 1` in the quarterly programs read | match, with seasonal intercepts added |
| Ten-year rolling window, p. 169 | 40 quarters ending at the origin, re-estimated at every origin | 61 quarters (France, Japan), 85 (UK), 48 (Germany) | match with the text; the programs deviate from it |
| Eq. (7)-(9), p. 169: iterate the law of motion on forecast hazards from the last observed rate | `flow.iterate`, `flow.law_of_motion` | `ufor_*` recursion | match |
| f = -ln(1 - F)/d, p. 170 | `flow.hazard`, d = 1 quarter | in the data sheets | match |
| F from unemployment by duration, p. 170 | not used; `flow.exit_probability` from the linked tables | in the data sheets | deviation: source fixed by DESIGN.md |
| Footnote 10, p. 171: f~ = l_UE + l_UI l_IE / (l_IE + l_IU) | `flow.exit_probability` | not in the programs | deviation: there a proxy that interpolates f within the year, here f itself, applied to probabilities before the hazard conversion |
| Accounting equation for s, p. 171 | `flow.inflow`, in rates (constant labour force within the quarter) | in the data sheets | match: recovers the authors' s, median relative gap 2e-8 or less in three countries |
| (u*), (beta*), discrete-FbF, eqs. (10)-(11), Giacomini tests | not implemented | present | out of scope |

## Choices

| Choice | Value | Origin |
|---|---|---|
| VAR variables | ln f, ln s in levels, d ln u | Table B2, p. 182: common to the UK, Germany, France and Japan rows |
| Lags | 1, every economy | Table B2: 1 for the four European countries. The article picks the specification per country by the smallest average out-of-sample error; that selection is not repeated |
| Window | 40 quarters | p. 169 |
| Inflow | accounting equation, given f and the ILOSTAT rate | p. 171 |
| Back-transformation | exp of the forecast logs, no variance correction | unspecified in the text; the programs solve the model deterministically |
| Seasonality | four quarterly intercepts in each VAR equation, estimated in the window | unspecified: the authors' series are adjusted (`jp.prg` adjusts over the full sample, which would leak here). Intercepts use past data only and give seasonal forecasts of an unadjusted rate |
| Minimum sample inside an admitted fold | more complete rows than the 7 coefficients, full rank | unspecified: the least that identifies the VAR; DESIGN.md's 16 quarters is the admission rule |
| Origin without a usable table | no forecast | unspecified: no imputation, as in the panel |
| Survey break in the rate at quarter q | the transition into q is void (s and d ln u missing) | unspecified: the accounting equation needs one survey on both sides; targets across a break are not scored, as in the panel |
| Sensitivity "linked inflow" | s from the linked table, S = P_EU + P_EI P_IU / (P_IE + P_IU), mirror of footnote 10 | unspecified: shows what the accounting equation contributes. Declared as secondary before the run; it never replaces the declared model |

## Departures that matter

1. No vacancies, GDP or benefit claims in the VAR: the article credits part of its accuracy to these indicators.
2. Outflow from linked survey tables (ages 15-74, linked respondents only), not from unemployment by duration; the
   rate is ILOSTAT's, ages 15+. The accounting equation absorbs the mismatch in s.
3. Quarterly transitions: a spell that starts and ends within the quarter is not seen. The law of motion is
   continuous in time, but f is measured from two points a quarter apart, not monthly.
4. Three states reduced to two with one ratio per quarter.
5. Unadjusted rates, with seasonality estimated from at most ten observations per quarter of the year.
6. Short histories: most economies start in 2010-Q2, so the first folds estimate
   7 coefficients per equation on about 18 quarters.
7. One specification for every economy instead of the article's choice per country.

## Tested

Interpreter: `implementations/unemployment-forecast/.venv/bin/python` (PY), from this directory, with
`PYTHONDONTWRITEBYTECODE=1`.

- `PY -m pytest -q -p no:cacheprovider`: 16 passed. The tests failed before the code existed, and five deliberate
  defects (one quarter of look-ahead, a longer window, a discrete law of motion, an ignored break, the wrong
  inactivity reduction) each turned at least one red; the last one did only after its hand-computed test was added.
- `PY toy.py` (simulated seasonal flows with known parameters): MAE at 1 to 4 quarters 0.154, 0.311, 0.461, 0.604
  against 0.140, 0.268, 0.396, 0.505 with the true parameters and 0.738, 1.194, 1.424, 1.682 for persistence.
- `PY -I parity.py DIR` (the authors' series, kept outside the repository). RMSE at the article's t+0, t+1, t+2,
  t+3, t+4, t+8 with each program's own window, then Table 3 (p. 173):
  France 0.20 0.35 0.51 0.68 0.83 1.24 against 0.19 0.35 0.51 0.68 0.83 1.23;
  Germany 0.14 0.35 0.58 0.79 0.99 1.67 against 0.13 0.33 0.56 0.76 0.94 1.64;
  UK 0.16 0.31 0.48 0.69 0.92 1.71 against 0.16 0.29 0.43 0.59 0.77 1.47. The UK gap at long horizons is
  unexplained. With the ten-year window of the text the errors are larger in the three countries.
- `PY coverage.py`: gate passed, 20 economies; folds 2015-2022 with 18 to 20 economies, folds 2012-2014 with the
  Netherlands alone (`Results/coverage.csv`).
- `PY run.py Results/run`, then `PY compare.py Results/run > Results/compare.md`: 2,392 listed cells, 2,215 with a
  forecast; a second run gave identical files. The rest lack a usable table at the origin (86 origins) or have a
  survey break there (2 origins). 16% of the fitted VARs have a root outside the unit circle; none was altered.

Not tested: Spain, Japan and the United States of Table 3; the (u*), (beta*) and discrete variants; targets of 2023
or later, which `data.py` drops before parsing.
