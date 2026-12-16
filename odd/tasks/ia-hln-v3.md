# IA-HLN v3 · partial releases without privileged margins
Local feat/ia-hln-v3 from 9200da2, ask-on-risk ~850 authored lines. Separate prototype, no remote runs or publication.
Runner: implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/ia-hln-v3

## Specs
S1. “continua” on the proposed “Transiciones completas, parciales o desconocidas.” “Márgenes poblacionales sujetos a incertidumbre.” “Abstención cuando la información sea incompatible.” Freeze releases, no current full-margin leakage.
S2. “Regularización hamiltoniana condicionada a la información disponible.” “Explicaciones que distingan evidencia observada de mecanismos inferidos.” Integrated prototype with explicit controls and a fallback.
S3. “explora alternativas y verifica al menos en pruebas conceptuales con los paises mas relevantes, incluyebdo colombia la novedad, buscando mantener buena prediccion, explicabilidad y inclueñyebdo las variables que has depurado.” “Entregar código, configuración y semillas del piloto.” Report what can be tested under each actual information set.

## Tasks
- T1 S1/S2 delegated complete aa501c2: independent differentiable row/total interval solver and verification.
- T2 S1/S3 delegated complete bd4e659: independent Eurostat release/window reconstruction and data checks.
- T3 S1–S3 inline complete 1fffcaf and e0c585e: use both interfaces to train, benchmark, audit, document and replay.

## Log
L1. continua
L2. Acceptance of the concrete v3 prototype after the feasibility probe. Parallel trigger: two independent multi-file tools, one for the geometry, another for the real information set. Parent owns their seam and git. RDD off globally. No shared API changes, rollback datasets/ia-hln-v3 and this log. Assumptions: input release at t precedes target t+1; proxy E and U origin row totals from the previous published destinations with ±2 thousand each and total ±2% (stress, not confidence), no exact current destination totals. The complete branch uses known data. Keep simulated and natural missingness, genuine unknown and Colombian national forecasts separate. Do not infer transportability or publication rights.
L3. Both writer handoffs observed missing-module RED then 4 tests GREEN each, repeated those checks. 445 authored lines; Risk: none. Natural stress has just five eligible targets, report all. No new library or installed environment.
L4. Integrated T1–T2 native assessment medium under_budget; RDD off. T3 RED missing model, runner, sign diagnostic and matched comparison. Corrected test using a target subsequently observed in other origins. 16 tests GREEN and 6 predecessor tests pass. All 36 fits replayed identically with new-folder collision refused (exit 2); matched CSV identical. Risk: none. No prior CLI changed. T3 337 + 472 authored lines (runner, matching diagnostic and evidence kept together); 1,254 total excluding generated files and log.
L5. GRU partial simulated MAE .36571 vs OLS .36461 and no-flow .36202; upper paired difference vs OLS +.00167 pp. 3 wrong conditional signs among 10,829 assertions (20,160 replicas, 240 windows); all three from Czechia 2024Q2. 5 natural cases, no latent truth. Colombia national reference separate; no linked estimate. See datasets/ia-hln-v3/README.md. Future work: calibrate assumption bands with prior periods, validate with fresh releases.
