# Third pilot: Transformer forecasts of E/U/I transition matrices
Branch feat/circulation-transformer-pilot from 67e6f6a; ask-on-risk ~1000 authored lines. Standalone empirical pilot, CPU only. No managed proposal/protocol change.
Runner: implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/circulation-transformer-pilot

## Specs
S1. “entrenar un Transformer markoviano y un Transformer port-Hamiltoniano directamente sobre las matrices de transición” — same audited 2,760-matrix release, calendar histories, features, seeds, budget, country weights. One-step, separate quarterly Eurostat and monthly series, no mixing or imputing. No Colombian historical averages as time series.
S2. “incluyendo variantes sin circulación, con circulación parcial y completa” — 0, 0.5, 1 strength; also re-evaluate fitted full models with frozen weights to distinguish structural intervention from refitting.
S3. “determinar si el Hamiltoniano aporta una ventaja real frente a su alternativa markoviana, manteniendo idéntica información y coherencia económica.” Report paired effects and limitations on probability matrices and linked-sample unemployment. Keep prior lagged and same-season controls and an unanchored continuous-time Markov control. Save outputs, curves, seeds and verification; no publication.

## Tasks
- T1 S1/S3 delegated complete 6e3d66d: calendar sample and baseline controls, tests and notes. Parallel writer trigger: independent, disjoint data and architecture work, each a substantial unit.
- T2 S1/S2/S3 delegated complete 330eca6: dynamical maps, structural checks, tests and derivation. Same parallel trigger as T1.
- T3 S1/S2/S3 inline complete 029bd49 / 94a413b: common Transformer, local cost probe, fitting, integration and locked configuration.
- T4 S3 inline complete 70e0f53: paired evaluation, diagnostic, reproducibility and reporting.

## Log
L1. “si” to “¿Quieres que diseñemos e implementemos ese tercer piloto?” after the proposal to “entrenar un Transformer markoviano y un Transformer port-Hamiltoniano directamente sobre las matrices de transición, incluyendo variantes sin circulación, con circulación parcial y completa.”
L2. Design before training: one native year of complete lagged matrices; training targets through 2019, validation 2020–22, evaluation 2023–25, reserve 2026. Primary common Eurostat dates in countries with all 12 test observations, secondary all eligible countries and monthly separately. Previously explored evaluation dates are not new confirmatory data. No project-altering setup or remote work.
L3. Primary full-vs-full matrix MAE in percentage points. The added pH restriction is invariance of an independently history-anchored reference during each step, NOT an exclusive property of pH. CTMC without this restriction separates continuous embeddability. A Markov chain with the same restriction is algebraically equivalent. No causal or structural superiority claim by construction.
L4. RED missing modules then GREEN 4 window, 7 dynamics (rerun by parent), 2 matched encoder checks. Q 896/184/280 train/val/test, M 669/72/97. No URY in train/val. Design and shared Transformer 029bd49. 205 + 308 + 249 authored lines; risk none (new standalone modules). RDD off globally, delegated committed range assessed medium under_budget.
L5. Runner RED absent module; GREEN 3 tests for outputs and invariants. Local single-thread CPU probe 49–73 s serial, observed 17.68 s Q plus 31.84 s M fits. 90 fits; 30,914 prediction matrices including references and frozen interventions. No tuning after release. 94a413b: +180 authored lines; RDD off; risk none (local isolated pilot).
L6. Scoring and curves RED missing functions, GREEN 19/19 suite, 2/2 complete frequency replays matched both compressed predictions and histories, evaluation CSV hashes reproduced, documentation and diff checks clean. Primary 20 countries × 12 target dates: anchored pH minus Markov +0.163 pp, 4/20 country wins; trailing mean strongest at 1.439. See README. No claim of Hamiltonian superiority. 70e0f53 adds 293 authored lines, 1,235 cumulative before tracking. RDD disabled globally, risk none (new isolated diagnostics).
