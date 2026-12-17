# Feature: full-r13 — full development run of experiments v04 (E5–E9)

Objective: carry protocol v04 from the verified r13 proof of concept to complete local full-scale runs whose record agrees with the protocol, then the full discussion. Workspace branch `feat/experimental-r13`; target repo `implementations/unemployment-forecast` branch `feat/r13-full` (from `feat/r13-poc` db8699c). Delivery: ask-on-risk. Test runner: `.venv/bin/python -m pytest -q` in the target.

## Specs

- S1. Full scale in a separate product. A product folder `Unemployment-Forecast-Full/` with package `Unemployment_Forecast_Full` (Smith derives the package from the name) holds `Experimental_AGREED.md`, its own `Results/`, `Notebooks/` and `__steps__` e5..e9, placement local. The pilot product `Unemployment-Forecast/` and its `Results/e5..e9` stay untouched (the PoC discussion cites them; Smith counts a folder with `Experimental_AGREED.md` as full, not PoC). Scale `FULL`: stride 1, linked seeds 801–803, national seeds 801–805 (separate key; E9 must not take linked seeds), bootstrap 10000 reps seed 1732; summaries carry the real scale label, never a hard-coded "pilot".
- S2. Strata (v04 "Timing and feasibility"): "In D score all 240 linked primary windows, 59 later windows, five genuine partial windows and 24 monthly windows, reporting each stratum separately. For statistically eligible linked B2 comparisons use the 220 common primary windows from 2023 Q2 through 2025 Q4." Plus an exclusion log (source, calendar key, reason).
- S3. Inference records: `Results/significance*.json` rows in Smith's schema (`comparison`, `test`, `statistic`, `p_value`, `p_adjusted`, `correction`, `effect_size`, `effect_size_name`, `ci_low`, `ci_high`, `n`, `alpha`, `hypothesis`, `experiment`), stable names (H6-risk-GRU, H6-risk-attention, H6-MAE-GRU, H6-MAE-attention, J1/J2 plus encoder and comparator); doubled block-length sensitivity; per-epoch `Results/history*` files; v04 verdict rules ("More than 5% undefined replicates, fewer than six complete primary blocks, failed design-power check or unexplained missing comparisons make the affected verdict inconclusive").
- S4. Run manifest (v04): "Store a full run manifest, model versions, split hashes, release calendar, ordered masks, exact seeds, controls, unrounded P/E/U predictions, errors, handling of abstention, per-seed checkpoints and per-epoch logs." and "Include failed runs, convergence, parameter counts, compute time and peak memory."
- S5. Design-power check as v04 declares it, feeding the verdict gate.
- S6. Per-experiment completion of what v04 declares and the pilot omitted: E5 published-mask real cases, shortcut controls, Colombian stock enumeration, signed widths; E6 frozen and re-encoded predecessor audit, reason codes, later/natural strata; E7 later/natural strata, coverage gates, unmatched/shared metrics, v3 fixed-band sensitivity and archived mixture replay, parameter counts, loss logs; E8 the full control ladder (seasonal, SARIMA-error regression with at least eight preceding quarters, OLS, four neural variants, published v4 decoder, fixed-U post), P/E MAE, gap and max change, descriptive rows; E9 the full J2 family including the protected-regression margin, annual breakdowns, traceable predictions.
- S7. Illustrative artefacts v04 declares (envelopes, disclosure sequences, projection displacement, forecast windows) under `Results/<e>/illustrative/` with figures drawn by the kit's `ps_figures.py`.
- S8. Then: experiments-reviewer report, local full walk, full `Results/discussion.json` complete with significance-backed verdicts and judge-reviewer contribution type, `/experiment-diagrams experiments` for operator validation. Nothing remote.

## Tasks

- T1 [S1] scale + full product + package + steps — delegated (experiments-build, Smith Build stretch) — done f831002
- T2 [S2] strata runner + exclusion log — delegated (experiments-build) — done fe4e615
- T3 [S3] significance mapper, histories, sensitivity, verdict rules — delegated (experiments-build) — done 503abe1
- T4 [S4] run manifest — delegated (experiments-build) — done 8d2f6fe
- T5 [S5] design-power check — delegated (experiments-build) — done 10ec7aa
- T6 [S6] E5..E9 completion — delegated (experiments-build) — done 2b199c9, 9ec6044, 763acc3, 25269a8, 8c46366
- T7 [S7] illustrative artefacts — delegated (experiments-build) — done 602a1aa (timing probe 7391380); figures need matplotlib (not installed)
- T8 [S8] review (experiments-reviewer), walk (experiments-walk), discussion inline, diagram — pending

Route evidence: Smith experimental-implementation delegates the Build stretch to `experiments-build` (SKILL.md "What this skill delegates"); one builder, sequential units, commits of ~400 lines.

## Log

- L1 (2026-12-16) User: "si, arranca experimental-implementation"
- L2 (2026-12-17) Operator placement: "Todo local (Recomendado)" — recorded with `discuss` for the rung and e5..e9; probe nextStep nothing-to-compare.
- L3 (2026-12-17) Gap map (explorer): only POC scale exists; ~1700–2300 changed lines across T1–T7. Smith check: `novelty_gate.complete_poc_discussions` and `server.py:660` treat a folder with `Experimental_AGREED.md` as full, so full results go in a separate product.
- L4 (2026-12-17) User: "si, apruebo el mapa, continúa"
- L5 Open, non-blocking: `tests/admissibility.json` is bound to r13 (proposal-implementation ruling); experimental verify reads audit "stale" against v04.
- L6 (2026-12-17) Build stretch closed (experiments-build, f831002..7391380, 53 files, +8490/-64). Parent spot check: `.venv/bin/python -m pytest -q` 111 passed (73 s); `git diff db8699c HEAD -- Unemployment-Forecast/` empty; diff limited to src/{Unemployment_Forecast,_Benchmark,_Full}, tests, pyproject.toml, Unemployment-Forecast-Full/. Fresh timing probe (18 arms): full local 8.65–12.97 s epochs only; builder's scratch extrapolation of non-epoch work (E5 2885 cases ≈ 280 s, power ≈ 61 s) gives ≈ 10 min total, under 1200 s (extrapolation, not tool output).
- L7 Open after build: Full verify structure/fidelity drift (harness package `Unemployment_Forecast_Full_Benchmark` outside granted surface; scaffold materialize --stage vs --adopt); `Results/timing.json` in no step's produces; matplotlib missing (optional `figures` extra); pilot verify validation `stale-sources` because shared src changed (re-executing pilot notebooks was forbidden in the brief).
- L8 (2026-12-17) Build continuation (f7ba101, 89acd10, 772342e): Full harness package written and adopted/sealed; report_digest/remote_stamp now import the pilot seal; matplotlib 3.11.2 pinned in `figures` extra and installed in target .venv (figures.draw exit 0 in scratch). Parent spot check: pytest 117 passed; pilot diff 0 lines. Full verify: structure ok, fidelity ok, report drift (inertConclusions until steps run), validation incomplete (verification.ipynb unexecuted), admissibility stale. Awaiting operator: (a) pilot `stale-sources` re-execute vs accept; (b) timing.json declaration needs a step-map change (add to one step's produces or add a sixth `timing` step).
- L9 (2026-12-17) T8 review: experiments-reviewer report persisted at Unemployment-Forecast-Full/Results/reviewer_report.{json,md} (target commit 9599abb): 1 blocker (E6 gate omits inside_retractions), 11 major, 12 minor; remote GPU no findings. Correction batch delegated to the builder for findings 1, 3-11, 13-15, 18-22 (v04 text settles them). Held for the operator: 2 (H6-MAE OLS = rolling regression vs training-only anchor) and 12 (E9 "first post-break eligible origin") need a v04 reading via /experimental-deliberation; 16, 17, 23 go to the discussion.

