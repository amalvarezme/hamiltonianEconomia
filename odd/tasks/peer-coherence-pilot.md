# Peer-country coherence pilot (standalone, not a managed successor to v03)
Branch feat/peer-coherence-pilot, off b2f1beb. Deliver locally, ask-on-risk, ~850 authored lines. Source: datasets/peer-coherence-pilot; isolated local target: implementations/peer-coherence-pilot.
Runner: implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/peer-coherence-pilot

## Specs
S1. “Consolidar los 19 países y congelar los datos.” Equal country weights, COL is a peer. Public anonymous ILOSTAT; no interpolation, crossing known breaks or missing quarters. Audit all eight inputs and hashes.
S2. “Implementar los referentes estadísticos del jurado.” B0 persistence, B1 seasonal naive, B2 dynamic regression with SARIMA errors, B3 damped seasonal change, B4 labour Markov. Same target dates, no future inputs, finite output.
S3. “Entrenar GRU y Transformer libres.” Predict participation, employment and unemployment rates together; five paired seeds 801–805, h=1 and h=4, eight prior quarters. Only train labels through 2021, validation labels 2022–23 before test, test 2024–25. Guard origin availability and all common comparisons.
S4. “Incorporar coherencia contable y reconciliación.” Same models C0 free, C1 nonlinear post-projection, C2 soft training, C3 exact training. Report unemployment MAE macro in pp, incoherence, seed histories, paired temporal uncertainty and limits. “Cada etapa debe entregar código, configuración, semillas, curvas de entrenamiento, tiempos de ejecución y resultados reproducibles.” No Hamiltonian, transfer study, publishing or remote computation.

## Tasks
- T1 S1 inline, complete 7174ea3: shared data and local environment; release eligibility checks.
- T2 S2 delegated, complete e8fa560: independent statistical controls, tests and notes.
- T3 S3/S4 delegated, complete 4ec6d58: independent neural and coherence methods, tests and notes. Parallel writer trigger: T2 and T3 each require substantial work on disjoint modules.
- T4 S1–S4 inline, complete 330b5b1: integration, timed local run, verification and reporting.

## Log
L1. “si” to “¿Autorizas que implementemos y ejecutemos esas primeras cuatro etapas del piloto?”
L2. Standalone empirical pilot per approved conversation, not a revision of the older monthly experiment. Shared arrays: X float (n,8,3), Y (n,3), percent [participation, employment/population, unemployment], oldest to newest. Time integer 4*year+quarter-1. Assumption: preliminary 5% relative margin, no confirmatory decision on eight quarters. Test windows must start after or at the most recent flagged break. No overwriting prior products.
L3. Python 3.14.10 isolated .venv, CPU torch 2.15.0+cpu and NumPy 2.5.5 cloned from the local unemployment-forecast site packages (offline resolver lacked that wheel). Both imports and tensors verified. No dependency edits to existing projects.
L4. T1 RED missing panel, then 2 tests passed; 1,767 quarterly cells, 836 in 2015–25. h=4 validation and test embargo h−1 after each training/validation label cutoff (67 / 95, not 97 / 146). Data checks and git diff --cached --check passed. 7174ea3: 179 authored lines, RDD disabled. Risk: none (isolated snapshot and tools).
L5. T2–3 RED missing modules then GREEN 9 controls + 5 networks (parent reran). B4 diagonal prior prevents zero labour force; flows not observed. Checks clean; combined committed assessment 7174ea3..4ec6d58 excluding declared unrelated untracked inventory: medium under_budget, RDD off. Risk: none, isolated pilot modules. Added 267 + 331 authored lines. Proceed with timing and run.
L6. T4 RED missing runner then report; GREEN 19/19. Standalone pilot local single-thread CPU, 2,400 updates in 60 fits. Timing probe projected 13.7–20.6 s; 14.57 s of fits, controls and reconciliation. Repeated run matched forecasts, scores, countries, history and paired CSVs byte-for-byte. Input hash, rows, links and git diff checks passed. 330b5b1: +382 authored lines (1,159 total before log). Risk: none (standalone pilot; no existing contracts changed). RDD disabled globally. No remote run or publication.
L7. 19-country h=1 regression MAE 0.3244 pp vs 0.4433 exact GRU, vs 0.4436 post-projection. Exact and reconciled rates both satisfy the tolerance. Only 8/5 common dates: no formal NI, p-values or multiplicity-adjusted claims. No Hamiltonian or transfer test. See datasets/peer-coherence-pilot/README.md.
