# v4b.3 — frozen transfer across systems and perturbation families

2026-12-12 (Bogotá), frozen before generating any transfer system. Local CPU
synthetic audit for r07, not a panel study. No tuning, replacement systems,
remote work, real data or model selection on target labels. Append amendments.

## What stays fixed

The [source pilot](PREREG_v4b2.md) saved scores rather than weights. Verify
its three source hashes and protocol against [its record](results_v4b2.json).
Reconstruct **only** the six already admitted students with fit(), training
seed 42701, original initialization IDs and settings. Before any target
evaluation require agreement to 1e−8 absolute with the stored source validation
and test RMSE per fit and all source active-cell scores, labels and indices.
Freeze parameters. No target adaptation, even of the thresholds. Single
thread, float64, 15-minute local limit; include the first timed fit. Abort on
failure. All estimates are conditional on this one source ensemble.

## Target systems

Twelve independent draws i = 0,...,11. NumPy generator seeds 43800+i for
parameters and 43900+i for fresh paths. Preserve two states, quadratic
energy, observation x₁, four inputs and the midpoint grid from v4b.2.
Draw the canonical rotation rate uniformly in [0.20,0.50]; two resistance
offsets in [0.54,0.65]; two angles in [0,2π); and add independent uniform
[−0.12,0.12] jitter to each entry of the three active port columns. Keep
the null exactly zero. Diagonal resistances are offset + 0.12 tanh(2dᵀz),
d a unit vector at the corresponding angle. Each system supplies 128 new
origins with the source law for initialization, six historical inputs,
future input amplitudes (0.2/0.6/1.2/1.8 cycling), and label permutations.
Only scalar histories and known inputs reach the student. No state or
oracle attribution is exposed to its scores. Evaluate at months 1, 6, 12.

## Different equivalence sets on the same paths

At midpoint z, set p = Kz, s = zᵀz, K a quarter turn. An independent
coefficient aᵢ in [−0.8,0.8] multiplies each nonnegative gate gᵢ. Add
Σ aᵢ gᵢ K to J and Σ (gᵢ/s)[aᵢ(pzᵀ+zpᵀ)+3|aᵢ|ppᵀ] to R, using
the continuous limit at zero. In each family Σ gᵢ ≤ 1. The two increments
act identically on z. The resistance eigenvalue loss is at most
0.8(√13−3)/2 < 0.243, below the minimum baseline 0.42. Thus all perturbed
systems have the same midpoint field. Test numerical equality and positivity.

- **Source** (diagnostic only): s/(0.2+s), the unchanged detector family.
- **Directional** (transfer): two independent gates s/(0.35+s) times
  (1 ± tanh(2dᵀz))/2 using the first system direction. Spatially distinct
  coefficients may have opposite signs.
- **Localized** (transfer): 4·0.15s/(0.15+s)², maximal at s=0.15 and
  tending to zero at high energy, unlike the source gate.

The families differ in functional form, not in the underlying skew/resistance
cancellation. They are fixed stress models, not a random population of
all possible equivalences. For each family compute interaction SHAP for
all corners by a separate NumPy midpoint recurrence and all 24 driver
orders. Linearity makes these corners exhaustive for each interval. Verify
source-family agreement with the existing Torch game to 1e−8. Keep the
v4b.2 output, energy, solver and Shapley checks. Reference margin is the
smaller of upper endpoint and negated lower endpoint. Above 0.01 means
ambiguous; below −0.01 stable; otherwise unresolved. Stability is relative
to that family only. Do not score sign error on ambiguous or unresolved cells.

## Evaluation

Freeze the v4b.2 structural score (mean source-family margin across fits),
seed spread, output SHAP magnitude and stable tie handling. Within each
system rank all 1,152 active cells once per method and withhold exactly half,
**before** applying any reference labels. Also evaluate the ideal-input
source score using true trajectories and dynamics, strictly a diagnostic
and not a deployable method. It still uses the wrong family on transfer.

Report per-system sensitivity and stable false-positive rate (FPR), retained
stable sign error, all class counts and RMSE. Require at least 30 ambiguous
and 30 stable cases per system/family for the primary comparison. Preserve
all results and disclose any missing system; no full transfer verdict with
missing support. Use unweighted system means, not pooled cells. For each
family report paired gains (structural minus comparator sensitivity and
comparator minus structural FPR) with descriptive 95% percentile intervals
from 10,000 paired resamples of whole systems, seed 44001. Count systems
winning on both rates. A favorable mean comparison needs both gains positive;
call it consistent only when both lower bounds exceed zero for both rivals
in both transfer families. No universal claim or multiplicity-adjusted test.

Secondary: break down the same global decisions by horizon and excitation,
without re-ranking. Report rates over systems with the relevant denominator,
including support counts. Compare errors of the ideal-input score to
diagnose mismatch; do not claim a causal error decomposition.
