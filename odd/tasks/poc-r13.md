# Smith proof of concept · r13 (E5–E9)
Rebuild implementations/unemployment-forecast on a new branch from feat/r08-pilot, bound to proposal r13 and experiments v04; ask-on-risk; runner: target .venv pytest plus implementation_cli verify/probe.
No remote launch, publication or gate passed on the operator's behalf.

## Specs
S1. “continua” after proposing the toy set and the E5–E9 proof of concept with /proposal-implementation, followed by the operator gate G-EXP-POC.
S2. Operator choice, verbatim: “Rehacer el actual (Recomendado)” — in implementations/unemployment-forecast, on a new branch, replace the r08 modules with the r13 objects by porting code from datasets/ia-hln-v3/v4 and flow-value-poc; keep the benchmark, report and remote infrastructure; r08 stays in git history.
S3. The object-to-module map must be approved by the operator before `materialize --stage objects` or any module write (Smith gate).
S4. The proof of concept is complete only when Results/discussion.json is complete and the operator verifies it (G-EXP-POC); no full experiments before that.

## Tasks
- T1 S2/S3 delegated explorer (mapping trigger: r13 equations, research code and target conventions exceed the inline budget): map objects to modules. Status: done.
- T2 S3 inline: draft the object-to-module map and ask the operator to approve it. Status: done; target commit d75aa32 on feat/r13-poc.
- T3 S2/S4 route decided after T2 (build stretch is delegated by Smith to implementation-build): port modules, invariant tests, fidelity clean, suite green. Route: delegated to implementation-build (Smith delegates the build stretch). Status: running.
- T4 S4 toy-set and local pilot of E5–E9, discussion scaffold, then operator G-EXP-POC. Status: pending.

## Log
L1. continua
L2. 2026-12-16 measurement: target on feat/r08-pilot, suite 21 passed; verify fidelity drift (attribution, dynamics, evaluation, forecast and benchmark bound to r08; data.py bound to experiments v01); Smith reads it as rebinding only because section labels did not move, but r13/v04 removed the r08 Shapley design, so rebinding alone would be false. r13 research code exists outside Smith in datasets/ia-hln-v3, datasets/ia-hln-v4 and datasets/flow-value-poc.
L3. Operator: “Rehacer el actual (Recomendado)”.
L4. Explorer map: 12 r13 modules; gaps with no prior code: E5 rational LP oracle, E6 direct midpoint solve, block bootstrap with Holm, SARIMA-error baseline; iahln and pilot_ia live in datasets/ia-hln-pilot.
L5. Operator: “Aprobar mapa” (12 modules with invariants, retire r08 modules, benchmark per E5–E9, statsmodels as new dependency).
L6. Target branch feat/r13-poc; __implementation__ rebound to r13 and v04 with premises (one-quarter linked U share and Colombian monthly U in pp; target-date block; MAE pp; lower); map recorded as unticked AGREED.md items; commit d75aa32. Build delegated.
