Objective: implement E16 of experiments v10 (exploratory whole-trajectory readings of the held-out forecasts) in implementations/unemployment-forecast.
Branch: target repo `feat/e16-trajectory` (from `feat/r25-v05`); workspace docs on `main`. Delivery: ask-on-risk. Test runner: target `.venv/bin/python -m pytest`.

## Specs

- S1. Protocol: `experiments/experiments-retrospective-unemployment-forecasting-and-selective-shapley-v11.md` (v10 until 2026-12-19, see L5), block "## Experiment [exp:E16] — Exploratory whole-trajectory readings of the held-out forecasts" (read it whole; it is the specification of TR1–TR4, the reproduction rule, groups, report tables, significance rows and figures).
- S2. Operator decision 2026-12-19, trajectory definition: "dale A" — one fitted model per origin; the fold model whose year holds the origin's first target.
- S3. Operator decision 2026-12-19: "sí, reentrena LSTNet con la regla de reproducción" — pooled LSTNet refitted in the held-out folds, admitted only if it reproduces the stored cells within 0.001 pp.
- S4. Operator decision 2026-12-19: "sí, reentrena PSANH con la regla de reproducción" — hybrid refitted in development folds 2012–2022 for calibration trajectories, same rule.
- S5. Operator approval 2026-12-19 of the object-to-module map ("si"): new `src/Unemployment_Forecast/trajectory.py` (E16, equations 10, 11); held-out hybrid trajectories read from `Unemployment-Forecast-Heldout/Results/runs/<Y>/unrounded.npz` (no re-inference needed: all four outputs stored); refits reuse `heldout.pipeline` and the `run_fold` path (data start only, no Shapley, no factorial), wrap `lstnet.evaluate`, `m.evaluate`, `sz.evaluate` without modifying them; outputs under `Unemployment-Forecast-Heldout/Results/e16/` and `Results/significance-e16.json`; tests in `tests/test_trajectory.py`; agreement items in `Unemployment-Forecast-Heldout/Experimental_AGREED.md`.
- S6. Timing probe before the refits; local only if the estimate is at most 20 minutes, else a cloud host.
- S7. Results discussion recorded under v11 including E16 (the current discussion is bound to v05).
- S8. Operator decision 2026-12-19 ("a"): TR3 uses E11's calibrated half-widths centred on the trajectory forecast (the TR4 centre); the as-built intervals reported beside it, no verdict; published as v11.

## Tasks

| ID | Specs | Route | Status | Evidence |
|---|---|---|---|---|
| T1 | S1, S5, S8 | delegated (skill: experiments-build); review fixes inline | done | target 98710ea, 8becf39; 15 trajectory tests, suite 199 passed; verify v11 fidelity ok |
| T2 | S6 | delegated with T1 (probe) | done | Results/e16/timing.json: dev 2016 37.5 s, held-out 2023 48.9 s; 14 folds 0.7-1.1 min wall on 24 cores; local |
| T3 | S2, S3 | inline | done | 14 refits admitted (dev 11/11 within 5.0e-5 pp over 13977 cells; held-out LSTNet and comparators 0.0); target 669f940 |
| T4 | S4, S5, S6 | inline | done | report: figures re-laid 93da185, TR4 bound-aware verdict 2cec6f0 (RED first), coverage significance rows b58eb9b; 15 trajectory tests |
| T5 | S7 | inline + paper-reviewer | done | discussion under v11 complete 17a2721; contribution type Use-Inspired (unchanged) 3d74898; board 11/11 |

Route evidence: T1 is delegated because `experimental-implementation` assigns the build stretch to `experiments-build`.

## Log

- L1 2026-12-19 (operator, verbatim): "vamos con la experimebtal deliberarion, para revisar medidas conjuntas de trayectoria, y explora que alternativad similares pidenos medir sobre los resultados ya corridos, grupo de economias con trayectorias completas, cambios en el error de dichas trayectorias, intervalo conformal sobre trayectorias"
- L2 2026-12-19: v10 published with E16 (receipt v10, audits PASS); E16 SOTA citations 5/5; atlas coverage clean.
- L3 2026-12-19: verify against v10: suite 184 passed, fidelity ok. Fold-2022 replay reproduced hybrid, LSTNet, ridges, naive, persistence, SARIMA and factorial cells exactly; local linear differs in development by at most 0.074 pp (KNOWN_REPLAY_DIFFERENCES). Hybrid fold time 140 s (both starts, Shapley).
- L4 2026-12-19: experiments-build returned 98710ea. Module written before its tests (no observed RED); six deliberate mutations each failed their invariant test. Readings chosen where the protocol is silent (in summary.json `readings`): TR3 uses E11 intervals as built; coverage CI two-sided 95% economy bootstrap; BH over 20 p-values, row p = larger of the two bootstraps; Quaedvlieg complement = aSPA with moving-block bootstrap, block 4; persistence/seasonal naive taken from sz.prepare; figures under Results/e16/figures/ instead of the protocol's Results/illustrative/e16-*.png (edit surface). Probe reproduction: dev 2016 admitted (max 5.0e-5 pp, 1344 cells), held-out 2023 six comparators admitted (0.0).
- L5 2026-12-19: experiments-reviewer on 98710ea: no blockers; findings 1-10 in Results/e16/reviewer_report.md. Operator chose (a) for finding 1; v11 published (receipt v11, audits PASS, acknowledged loss of the old coverage-table header). Fixes inline in 8becf39 with RED observed first (5 new/changed tests failed, then green): TR3 centred + as built; TR4 group status inside/outside/undecided, undecided -> inconclusive; economies column; figures to Results/figures and Results/illustrative; staged refit folders; EXCLUDED -> inconclusive in summary verdicts; Bonferroni unbounded labelled. Finding 4 (overlapping origins in the quarter bootstrap) owed to the discussion. Citations check clean, board 11/11 phases.
- L6 2026-12-19: operator "si" to refits and report. Refits took 8.2 min (dev, 11 jobs) and 4.4 min (held-out, 3 jobs), not the ~1 min estimated: per-fold time grows ~10x under CPU contention. Readings: TR1 LSTNet supported, local linear / seasonal naive / persistence partially, ridges inconclusive; TR2 LSTNet supported, others partially; TR3 not supported (Balkans not supported, Europe and Latin America inconclusive); TR4 not supported (Balkans and Latin America over-cover at 1.000, Europe 0.971 [0.942, 0.994]); Latin American band quantile 12-18 from pandemic calibration errors. TR4 verdict rule changed to inconclusive only when the undecided group could change the verdict (unfavourable direction; reported to operator). Ridge rows looked identical at 3 decimals: checked, -0.0181 vs -0.0177. discussion_cli link would have emptied H1-H6 proposal links (r25 sky lists no experiments); stored links restored. Board 11/11.
- L7 2026-12-19: paper-reviewer reclassified under v11: Use-Inspired (74), unchanged; E16 exploratory leaves type unchanged. Recorded 3d74898; board 11/11 phases, 6/6 gates. Feature E16 complete; push and workspace commit await the operator.
- L8 2026-12-19: operator "sí, haz push y abre el PR". Pushed feat/e16-trajectory; PR https://github.com/amalvarezme/unemployment-forecast/pull/1 against main (single PR, ~1.4k authored lines + generated Results). Workspace commits d054382, bba64fd (main, not pushed).
