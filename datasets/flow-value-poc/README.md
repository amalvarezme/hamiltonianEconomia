# Flow value: when should a labour forecast make a mechanistic claim?

**Recommendation:** keep unemployment forecasting and transition identification as
separate deliverables. Preserve a strong statistical forecast while reconciling rates.
Report a circulation explanation only to the extent identifiable from the actual data.
The port-Hamiltonian (pH) structure is a tested diagnostic and regularization option,
not a prerequisite or an established advantage.

[Novelty, objectives and jury response](NOVELTY.md) · [Original rate design](PLAN.md) ·
[Rate methods and comparisons](FORECAST.md) · [Colombia monthly](MONTHLY.md) ·
[Identification witnesses](BOUNDS.md) · [Frozen interventions](CURRENT.md) ·
[Sharp sensitivity range](ORBIT.md)

## Three questions, three different answers

1. **Is direction identified?** Both signs of a signed three-state contrast are
   compatible with observed quarterly margins in 1,668/1,677 hypothetical closed-cohort
   problems (73/73 in Colombia). For Colombia, 2025Q3→Q4, two exact tables even match
   total mobility and all bilateral totals but reverse direction. These are witnesses,
   not estimates. [Serbia](BoundsResults/examples.json) adds an independent source of
   measured flows: an equal-margin, equal-mobility alternative incurs a different cost
   against a pre-period bound. This does not rescue the costate residual.
2. **Could direction move the forecast?** The [signed-current envelope](ORBIT.md)
   is exact *conditional on* the stationary weights and traffic of a frozen forecast.
   It is not a prediction interval. Among 240 quarterly observations per method,
   all 22 narrow pH and 11 narrow seasonal model-dates missed the outcome across
   seeds. No narrow case survived the illustrative 0.005 total-variation sensitivity.
3. **Does it help?** With 20 countries and fixed weights, circulation changes the
   linked-sample unemployment forecast by 0.03477 pp in mean absolute terms for
   discrete Markov but only 0.00866 pp for pH. Improvements in MAE versus each
   frozen-zero model were +0.00730 and −0.00024 pp respectively. Both lost to
   seasonal persistence. Error due to cohort mismatch alone, applying the true
   target matrix to lagged shares, averaged 0.01531 pp; this is an ex-post diagnostic,
   not a lower bound on predictive error. [Full audit](CurrentResults/summary.json).

## Prediction and explanation

This separate test uses national labour force survey **rates**, not the linked-sample
rates above. All monthly rows below refer to Colombia. The quarterly rows are equally
weighted over 19 countries; Colombia is not a special training target. Errors in pp.

| Unemployment MAE | Colombia, 1 month | 19 countries, 1 quarter | 19 countries, 4 quarters |
|---|---:|---:|---:|
| Same period last year | 0.8543 | 0.5338 | 0.5217 |
| Regression with SARIMA errors | 0.2860 | 0.3244 | 0.6849 |
| Fixed anchor, reconcile other rates | 0.2860 | 0.3244 | 0.5203 |
| Matched free residual net | 0.3390 | 0.3613 | 0.5267 |
| Reconcile free net after training | 0.3377 | 0.3533 | 0.5261 |
| Enforce identity in training | 0.3372 | 0.3608 | 0.5267 |
| Storage H | 0.3094 | 0.3311 | 0.5264 |
| Storage H and 0.015 pp cap | 0.2898 | 0.3237 | 0.5230 |

The four-quarter anchor is damped seasonal change, not the regression. The cap
guarantees limited movement only against its particular reference. In the monthly
test, 118/120 corrections reached it; the capped H and capped generic forecasts
are virtually indistinguishable. The one-sided 95% upper MAE difference against
the Colombian monthly regression is +0.0315 pp without the cap and +0.00501 with
it, versus an illustrative 0.020 pp margin. Conditioning on a single reference is
not protection against all other baselines. See the [minimax check](RateResults/margin.csv).

**Variable controls:** season, history, country (international only), CPI, FX,
industrial production, education, missingness and a separate limited vacancy test.
[Same-H ablation](MatchedResults/scores.csv) suppresses economic values while retaining
masks and the penalty. Values did not improve average uncapped U MAE on any of the three
tasks. Attributions explain the correction only; check signs across seeds, not just a
single curve. No mechanism can be inferred from input contributions alone.

## Inspect an observation or reproduce

- [Quarterly forecasts](RateResults/forecasts.csv), [country metrics](RateResults/countries.csv),
  [paired screens](RateResults/paired.csv), [effects](RateResults/explanations.csv),
  [stability](RateResults/stability.csv) and [history](RateResults/history.csv).
- [Monthly Colombian forecasts](MonthlyResults/forecasts.csv),
  [effects](MonthlyResults/attributions.csv), [paired screens](MonthlyResults/paired.csv).
- [Per-country feasible bounds](BoundsResults/summary.json),
  [linked-country sensitivity](CurrentResults/country.csv) and
  [joint-range audit](OrbitResults/country.csv). These are different populations.

Run from this directory. Retain the previous data and pilot folders as siblings.
Use the isolated Python environment recorded in [run.json](RateResults/run.json):
Python 3.14.10, NumPy 2.5.5 and PyTorch 2.15.0+cpu. No downloads or credentials.
Set PY to its absolute Python executable. The released outputs need not be overwritten.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    "$PY" -B -m unittest discover -v
    "$PY" -B current.py --check
    "$PY" -B orbit.py --check
    "$PY" -B bounds.py --output FreshBounds
    "$PY" -B study.py probe FreshTiming
    "$PY" -B study.py run FreshQuarterly
    "$PY" -B monthly.py FreshMonthly
    "$PY" -B matched.py FreshMatched

The last command reads the released with-value forecasts, then fits 15 additional
masks-only controls. The 90 quarterly and 35 monthly fits, plus these 15 controls,
use 801–805 and 40 epochs. Both complete runs matched on all numeric forecast,
comparison, historical-loss and explanatory outputs (excluding wall times).
`interpret.py` and `margin.py` regenerate stability.csv and margin.csv in RateResults.
`settings.json` plus the previous pilot settings and input hashes define the rate run.
These are retrospective feasibility checks on short histories, not a new preregistered
trial. No model has been refit to the 2026 target rates.
