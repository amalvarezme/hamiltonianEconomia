# v05 held-out evaluation (E10–E15) of the frozen r25 hybrid
Objective: score proposal r25's frozen model once on 2023 Q1–2025 Q4 from raw-v05, per protocol v05. Branch: feat/ia-hln-v5 (workspace) and feat/r25-v05 (target). Delivery: ask-on-risk. Runner: implementations/unemployment-forecast/.venv (pytest for target tests; differential rerun of a development fold for the pipeline).

## Specs
- S1 Product `implementations/unemployment-forecast/Unemployment-Forecast-Heldout/` with `Experimental_AGREED.md`; operator approved name and map: "si, apruebo el nombre y el mapa, implementa".
- S2 The model code stays in datasets/mixed-panel; changes there are behaviour-preserving: environment parameters for raw directory, panel file and cutoff (v05 cutoff 2026*4), per-term loss logging (Ec. 5), year parameters in the report scripts. A development fold rerun gives identical predictions.
- S3 Target module `src/Unemployment_Forecast/heldout.py` with `__provenance__` for E10–E15 and r25 equations 1–11; runs folds 2023–2025 of the data-start and zero-start hybrid and of the comparators, writes significance rows, tables and figures of E10–E15 into the product's Results.
- S4 Invariant tests: no target outside 2023 Q1–2025 Q4; model code hash equals development; Shapley efficiency within 1e-6; seven contrasts with two bootstraps each.
- S5 Timing probe on fold 2023 before the run; local only if well under 20 min.
- S6 v05 verdict rules (published protocol) decide every verdict; discussion.json at stage full; paper-reviewer type.

## Tasks
- T1 (S2) parameterize pipeline + differential check — inline — done (workspace 0c70d50)
- T2 (S3,S4) heldout.py + tests + product holder — inline — done (target c753bb0; 9 held-out tests, suite 177 passed)
- T3 (S5) timing probe — inline — done (Results/timing.json: 8.2-12.2 min local CPU, placement local)
- T4 (S3) held-out run (needs operator launch authorization) — code review running (experiments-reviewer)
- T5 (S6) discussion, judge type, diagrams — pending

## Log
- L1 (2026-12-18) "si, apruebo el nombre y el mapa, implementa"
- L2 (2026-12-18) T1: report scripts parameterized; checks, uncertainty, explain3 and dissipation regenerate byte-identically (0c70d50). Frozen inputs: ILOSTAT and flows hashes identical to development; panel.csv rebuilt from raw-v05 byte-identical; model files hash to final0-fullweight/2022/run.json.
- L3 (2026-12-18) Fold-2022 replay under the v05 cutoff: rows, hybrid predictions (data and zero start), Shapley, LSTNet, both pooled ridges, persistence, seasonal naive and SARIMA identical to development. Local linear differs in 324 of 418 forecasts (max 0.074 pp): Results/rolling was written 22:07 on 2026-12-17 by an uncommitted mixed.py, before 0a80899 (22:25); the committed code gives the same values at both cutoffs. Recorded as KNOWN_REPLAY_DIFFERENCES. Shapley efficiency residual 2.4e-7. The country embedding penalty is identically zero (embedding initialised at zero and never moves), shown as such in the loss-term record.
- L4 (2026-12-18) Package __implementation__ stays bound to r13/v04 (tests/test_manifest.py and the v04 products read it); heldout.py declares r25 in its own __provenance__.
- L5 (2026-12-18) T2/T3: heldout.py, tests/test_heldout.py, product Unemployment-Forecast-Heldout (holder, Results/replay/2022, Results/timing.json) committed c753bb0. verify: fidelity ok, no missing provenance, no invariant without test; structure gaps are the scaffold this domain cannot materialize (Notebooks/Data/Models, a per-product package). Report smoke-tested on the fold-2022 replay in scratch: all tables, 28 significance rows and 8 figures produced. Timing: one fold 184.6 s; estimate 8.2-12.2 min local.
