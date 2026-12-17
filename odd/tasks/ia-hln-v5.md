# IA-HLN v5 · disclosure and matched-response proof of concept
Local feat/ia-hln-v5 from b936819, ask-on-risk, ~750 authored lines; datasets/ia-hln-v5 only. Preserve v4, r13, v04 and all prior results. No external publication.
Runner: implementations/unemployment-forecast/.venv/bin/python -B -m unittest discover -s datasets/ia-hln-v5 with target src on PYTHONPATH.

## Specs
- S1. "Certificar explícitamente los tres estados de identificación." Distinguish strict direction (retain polarity), exactly zero and unresolved. Treat infeasibility as an exclusion, not a fourth scientific state.
- S2. "Estimar el valor de la información adicional y seleccionar qué celda revelar." Propose at most one hidden entry without inspecting its value; compare against uniform revelation and a hindsight ceiling on the same rows. Never impute a missing truth for evaluation.
- S3. "Comparar el mecanismo hamiltoniano contra alternativas no hamiltonianas bajo idéntica información y capacidad." Pair encoders, parameter budgets, inputs, initializations and training conditions; use a shape control and an algebraic equivalence check.
- S4. "conservando intacta la versión actual" and "formulación matemática y una prueba de concepto de IA-HLN v5". Standalone local exploratory work; no change to approved documents or claim of independent confirmation.
- S5. "Consider freezing the selector on an independent panel with explicit costs and feasible release restrictions before promoting v5 to a managed revision." Accepted with "si" and "continua con el panel independiente". Assumptions: the independent panel is the non-peer Eurostat economies, never fitted, selected, calibrated or scored by v4/v5; design, code and tests are committed before any panel outcome is computed; costs are a declared per-request price; the feasible-release restriction is each agency's own earlier suppression history. Local only; no managed revision.

## Tasks
- T1 [S1,S4] inline — done d3853b9; RED missing module, GREEN 3 tests.
- T2 [S2,S4] inline — done e622d7d; RED missing policy and off-diagonal control, GREEN 8 tests including T1.
- T3 [S3,S4] inline — done 0283faa; RED, GREEN 11 cumulative tests.
- T4 [S1–S4] inline — done d7c6121; RED then 14 tests passed; fresh full replay byte-identical.
- T5 [S5] inline — done 2107df4; RED 8 errors (missing functions), GREEN 8 tests; pilot 14 tests unchanged.
- T6 [S5] inline — done (this commit); one run, second run byte-identical, pilot replay byte-identical.

## Log
- L1 "si" to "¿Apruebas que avancemos con la formulación matemática y una prueba de concepto de IA-HLN v5?" after the three objectives above.
- L2 Sequential shared decision path; each unit consumes the preceding one's exact outputs. Existing tracked Eurostat snapshot, calibrated v4 bounds and training-only anchor from local implementation 2cb8478. Historical and stress data already inspected. No independent prospective inference. RDD off globally.
- L3 T1 d3853b9 uses v4 sharp endpoints and an explicit infeasibility exclusion. Design fixed before fitting. Risk: none; RDD disabled.
- L4 T2 e622d7d: first replay resolved 6392/6660 after one observation; added post hoc off-diagonal and first-cell controls to test how much is due to easy choices. Risk: none; RDD disabled.
- L5 T3 0283faa implements a restricted lossless subfamily, not a claim that scalar function classes identify physics. Equal initial weights and parameter counts. Risk: none; RDD disabled.
- L6 T4 d7c6121: 18 paired exploratory fits, 432 epochs, 8,372 mask rows. Correct resolution: primary 6376/6660 vs training rule 6267; later 1540/1652 vs 1523. No Cayley advantage over tanh. Second final run 5.76 s; all six files identical and all output hashes verified. Risk: none; RDD off. ~723 authored lines excluding generated evidence and log. Local only; no managed changes, new target labels, publication or approval.
- L7 2026-12-17 "si" to the independent-panel proposal, then "continua con el panel independiente". Panel lives in datasets/ia-hln-v5/panel/ because pilot.py hashes every *.py beside it; existing modules stay byte-identical. Eligibility counts per non-peer country inspected before design (no outcomes): ~278 windows in 12 economies.
- L8 T5 2107df4 committed design, code and tests before scoring. T6 single run 13 s: 12 economies, 278 windows, 7,154 eligible rows. Primary selected−historical +1.90 pp, cluster 95% [+1.14, +2.58], replicates (10 countries gain, ESP/GBR 0, MKD −2). Secondary vs uniform +11.26 pp. Wrong 18 vs 14. Costs: selector best to λ=0.5; at λ=1 no request is best. Restriction blocks 505/2,906 requests and leaves 6,303 correct. ESP 581/672 infeasible under the peer box. Risk: none (standalone files; no shared code changed). RDD off. Local only; no managed revision.

- L9 2026-12-17 "dale acepto" to C1–C5 and "si, publica r14". Managed r14 published (sha256 ec9f937d…, audit PASS) with (Ec. 9)–(Ec. 11), P7/H7 and the Hamiltonian downgrade; overlay r14.sky.json and graph rendered (ATLAS_WELL_FORMED). Sandbox proved that replacing a section with body-only text deletes its heading. Owed: line 4 still links r13.graph.html; citations for H7 and Eq. 9–11 (sota-scout journal pass running); paper-reviewer reclassification. P7 cited with jae.2944, obes.12677, for.3276. proposals/ is gitignored.
- L10 2026-12-17 "no conozco ninguna, continua con r15 corrigiendo las críticas" then "si, acepto y publica r15". r15 published (sha256 99702839…, audit PASS, line 4 links r15.graph.html; the title entry covers only the preamble). Judge: Use-Inspired 80 (from 88). Critiques 1,4,7 addressed; 2,3,5,6 partly. New: N1 guarantee drops the nested-nonempty condition; N2 η vs evaluation price; N3 two anchors (0.36461 vs 0.36126); N4 only GRU Cayley MAE, tanh lower; N5 Dobra–Fienberg fit; N6 "most likely" vs uncalibrated.
