# GDP input pilot (development folds 2012-2022)

Design: `DESIGN.md` (unchanged). **Result: the decision rule is not met; GDP stays out.** All tables:
`Results/summary.md` (numbers in `Results/summary.json`); predictions per arm and fold in `Results/<arm>/<year>/`.

## Departure from DESIGN.md

The no-GDP local linear comparator is not the stored one: it was regenerated for all folds with the committed
`datasets/mixed-panel` code (`Results/A/<year>/`). Why: the fold 2016 control did not reproduce the stored rows
(max 0.5507 pp), and the run stopped there. Folds 2012-2015 of `Results/rolling` record the committed `mixed.py`
(hash `b89bfab7...`) and reproduce exactly; folds 2016-2022 record `3e908fd3...`, which no commit holds, and
differ in 174 to 222 cells per fold (`Results/local_linear_diagnosis.json`; MAE without 2020-21, stored /
committed, h1 to h4: 0.404/0.404, 0.607/0.607, 0.738/0.741, 0.926/0.928). Decided by the parent agent before
any GDP arm was run. The hybrid and the ridge use the stored predictions; a rerun of arm A reproduces both in
all 11 folds (max deviation 0.0 pp).

## Choices fixed in code before any arm was run

- Placebo permutation: among the economies that have a series.
- Local linear: the standardized GDP channel over the same four lags as unemployment, missing as 0.
- "No horizon worsens": applied to both B and C.
- Unit: among chain-linked volume units, the one with most quarters (ties: order in `download.UNITS`).

Every table is restricted to the cells all four arms predict (the committed local linear leaves a few blank).

## Commands

From this directory, with `PY=../../implementations/unemployment-forecast/.venv/bin/python` and
`OMP_NUM_THREADS=1`:

```
python3 download.py                                  # raw/ and raw/manifest.json (network)
$PY -B -W ignore -m unittest test_gdp test_pilot_summary
$PY -B run.py Results/control/2016 A 2016            # refuses an existing folder
$PY -B control.py                                    # exits 1: stored local linear differs
$PY -B -W ignore diagnose.py
$PY -B driver.py                                     # 44 jobs, 8 processes; keeps finished folders
$PY -B -W ignore pilot_summary.py
```

## Data

Eurostat `namq_10_gdp` (22 economies, unadjusted, chain-linked index 2010; reuse authorised with source
acknowledgement, Commission Decision 2011/833/EU). World Bank Global Economic Monitor `NYGDPMKTPSAKD`
(COL, CHL, MEX, PER, URY; seasonally adjusted, the only constant-price form it serves; CC BY 4.0).
DOM has no series and keeps a masked channel. Requests stop at 2022Q4.
