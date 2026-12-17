# IA-HLN v5 · disclosure and matched-response proof of concept
Local feat/ia-hln-v5 from b936819, ask-on-risk, ~750 authored lines; datasets/ia-hln-v5 only. Preserve v4, r13, v04 and all prior results. No external publication.
Runner: implementations/unemployment-forecast/.venv/bin/python -B -m unittest discover -s datasets/ia-hln-v5 with target src on PYTHONPATH.

## Specs
- S1. "Certificar explícitamente los tres estados de identificación." Distinguish strict direction (retain polarity), exactly zero and unresolved. Treat infeasibility as an exclusion, not a fourth scientific state.
- S2. "Estimar el valor de la información adicional y seleccionar qué celda revelar." Propose at most one hidden entry without inspecting its value; compare against uniform revelation and a hindsight ceiling on the same rows. Never impute a missing truth for evaluation.
- S3. "Comparar el mecanismo hamiltoniano contra alternativas no hamiltonianas bajo idéntica información y capacidad." Pair encoders, parameter budgets, inputs, initializations and training conditions; use a shape control and an algebraic equivalence check.
- S4. "conservando intacta la versión actual" and "formulación matemática y una prueba de concepto de IA-HLN v5". Standalone local exploratory work; no change to approved documents or claim of independent confirmation.

## Tasks
- T1 [S1,S4] inline — specification and interval certificates, in progress.
- T2 [S2,S4] inline — conditional choice, replay and leakage tests, pending T1.
- T3 [S3,S4] inline — paired learning on T2 disclosures and matched controls, pending T2.
- T4 [S1–S4] inline — replay, evidence and interpretation, pending T3.

## Log
- L1 "si" to "¿Apruebas que avancemos con la formulación matemática y una prueba de concepto de IA-HLN v5?" after the three objectives above.
- L2 Sequential shared decision path; each unit consumes the preceding one's exact outputs. Existing tracked Eurostat snapshot, calibrated v4 bounds and training-only anchor from local implementation 2cb8478. Historical and stress data already inspected. No independent prospective inference. RDD off globally.
