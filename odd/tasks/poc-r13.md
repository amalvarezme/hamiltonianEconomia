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
- T3 S2/S4 route decided after T2 (build stretch is delegated by Smith to implementation-build): port modules, invariant tests, fidelity clean, suite green. Route: delegated to implementation-build (Smith delegates the build stretch). Status: done; verified independently (no blockers), fixes 89b8d89.
- T4 S4 toy-set and local pilot of E5–E9, discussion scaffold, then operator G-EXP-POC. Route: local pilot delegated to implementation-walk (Smith walk stretch); discussion inline. Status: pilot running.

## Log
L1. continua
L2. 2026-12-16 measurement: target on feat/r08-pilot, suite 21 passed; verify fidelity drift (attribution, dynamics, evaluation, forecast and benchmark bound to r08; data.py bound to experiments v01); Smith reads it as rebinding only because section labels did not move, but r13/v04 removed the r08 Shapley design, so rebinding alone would be false. r13 research code exists outside Smith in datasets/ia-hln-v3, datasets/ia-hln-v4 and datasets/flow-value-poc.
L3. Operator: “Rehacer el actual (Recomendado)”.
L4. Explorer map: 12 r13 modules; gaps with no prior code: E5 rational LP oracle, E6 direct midpoint solve, block bootstrap with Holm, SARIMA-error baseline; iahln and pilot_ia live in datasets/ia-hln-pilot.
L5. Operator: “Aprobar mapa” (12 modules with invariants, retire r08 modules, benchmark per E5–E9, statsmodels as new dependency).
L6. Target branch feat/r13-poc; __implementation__ rebound to r13 and v04 with premises (one-quarter linked U share and Colombian monthly U in pp; target-date block; MAE pp; lower); map recorded as unticked AGREED.md items; commit d75aa32. Build delegated.
L7. Build returned: 12 modules with provenance and mutation-checked invariant tests; r08 modules retired; benchmark E5–E9 steps e5..e9 local with one notebook each; target commits d29df10..690296d. Parent spot check: suite 51 passed; verify structure, fidelity, audit ok; validation incomplete (notebooks unexecuted), agreements open (fixtures item), report drift (inertConclusions, undeclaredRecords from old Results/e1).
L8. Builder deviations to relay: SARIMA comparator is a numpy conditional-grid regression with statsmodels as cross-check only; bootstrap reps default 10000 (v04) vs 5000 in r13 eq 8; datasets/ph-forecast-toy-poc is not a linked-release fixture, seeded synthetic fixtures used instead; target .git/info/exclude now ignores Unemployment-Forecast/diagrams/; statsmodels 0.15.0 pulled scipy and pandas into the target venv.
L9. Independent verifier: no blockers. Ports match sources numerically (bottleneck, cayley, releases, joint, monthly, retraction, accounting max diff 0); oracle agrees with vertex enumeration on 400 boxes; bootstrap and Holm match hand computation; 8 mutations all caught. The numpy conditional grid is faithful to v04 Statistical references (statsmodels gap 0.008 pp on real data). S1 partial, S2 and S3 covered, S4 not covered (discussion.json still the stale r08 rehearsal). Non-blocking: v04 design-power check not implemented in evaluation.verdict.
L10. Fixed inline in 89b8d89: AGREED baseline wording aligned to v04, stale r08 ladder item removed, statsmodels cross-check tolerance 1.0 to 0.3 pp (measured 0.24). Suite 51 passed.
L11. First walk: E5, E8, E9 ran; E6, E7 held at the 20-minute rule on a recorded estimate inflated by a one-off first-call cost (joint-gru 0.465 s vs 0.003 s warm); timing.json carried an environment key the estimator schema refuses; notebooks printed no source stamp; position sequence still the r08 E1 item.
L12. Fixed inline: 5147f1b (warm-up excluded with RED/GREEN test, schema-only record, report_digest stamp in e5–e9 and probe; suite 52 passed); re-timed and recorded estimate (poc upper 173.29 s, full 1188.26 s, both local); db80c51 position sequence E5–E9 with notebook witnesses. Second walk running all five steps.
L13. Second walk: E5 (607 cases, max endpoint discrepancy 7.1e-15 pp, gate true) and E6 (non_nested 0, reversals 0, erasures 0, strict 687, closed form vs direct 1.3e-15 pp) ran; E7 raised "need 8 uninterrupted periods before the origin" in the OLS reference on real data; E8, E9 blocked by sequence.
L14. Fixed inline 11850c3 (RED/GREEN test): OLS windows without 8 uninterrupted prior quarters are absent, MAE non-inferiority scored on eligible common windows (v04 E7), counts reported as ols_windows/ols_absent. Suite 53 passed. Third walk running all five.
