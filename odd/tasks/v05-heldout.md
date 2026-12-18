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
- T1 (S2) parameterize pipeline + differential check — inline — pending
- T2 (S3,S4) heldout.py + tests + product holder — inline — pending
- T3 (S5) timing probe — inline — pending
- T4 (S3) held-out run (needs operator launch authorization) — pending
- T5 (S6) discussion, judge type, diagrams — pending

## Log
- L1 (2026-12-18) "si, apruebo el nombre y el mapa, implementa"
