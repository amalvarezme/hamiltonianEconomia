# v4b.5 — can a coarser sign rescue a withheld explanation?

Frozen 2026-12-12 (Bogotá) before calculating the fallback outcomes. This is
a local synthetic audit for r07. Do not tune the reporting policy or fit to
any target system. The earlier cohort is a replay; the new cohort is the
primary test. Append deviations rather than replacing failed criteria.

## Population and replay checks

Reconstruct the six frozen students through the v4b.3 hash/score gate; verify
the v4b.4 results digest and source hashes. Reuse the v4b.4 three-family
envelope U for interaction SHAP. Keep all its decisions. Do not substitute
the expanded-reference label for the fitted gate. Replay 16 systems with
seeds 44800+i and paths 44900+i and require the original U counts overall
and by horizon for each system. Independently draw 16 more systems using
45800+i and 45900+i, i=0,...,15. Same v4b.3 generator, 128 origins, three
active inputs, one null, 16 coalitions and horizons 1, 6 and 12 months.
Only the active cells with U **withheld** are eligible for rescue. No
selection by true stability, amplitude or forecast performance. The null
is a separate negative control. Single-thread CPU, float64, 15-minute limit.

## Reporting policy and reference

1. Keep the fine interaction sign where U releases it. Otherwise take the
   signed sum of J and −R Shapley **within each fit**. Never add marginal
   interval endpoints: these two components change together. Release its
   sign only when all six values are above 0.01 or all below −0.01. Else
   withhold the internal sign. Always keep output SHAP. No alteration of
   predictions. This is a claim about the combined internal field, not the
   missing J sign. Do not assume direct forcing is reliably signed too.
2. For a stricter secondary rule require the same consensus on direct
   forcing G as well. A paired explanation is supported only if both signs
   match material simulator contributions. A physically active driver can
   have zero direct projection onto the observed coordinate.
3. Use the existing signed substep games and check state, energy, efficiency
   and output closure (<1e−8). Independently compute the oracle from NumPy
   midpoint paths and all 24 permutation orders, without the neural code.
   For constant inputs, constant port matrix and the x₁ readout, direct
   Shapley equals h times the driver's first-row port coefficient times
   its scenario amplitude. Check that formula against fitted and oracle
   games, and check internal = output minus direct up to numerical residual.
   The reference field and ports are invariant across U and the held-out
   energy shear X. This is not a claim of invariance under arbitrary changes
   to the port map. Fail on nonfinite values, failed convergence or checks.

## Endpoints

Within each system and cohort report eligible cells, released, correct,
opposite to a material reference, and released against a near-zero reference
(absolute value ≤0.01). Count near-zero references as unsupported, not as
known sign errors. Report coverage = released/eligible, useful recovery =
correct/eligible and unsupported share = (opposite + near-zero)/released.
Also report the reference magnitude and internal absolute error of ensemble
mean estimates on released cases; sign accuracy does not certify magnitude.
Keep the original U releases distinct from fallback releases. Check overall
resolution against true U and expanded U ∪ X for fine releases. Break down
the fallback by horizon and physical port; report false releases on nulls.

Rank the same eligible pool per system by absolute ensemble mean of
(a) negative direct forcing and (b) output SHAP. Retain exactly as many
as the internal consensus released, break ties by stable index order and
use the sign of each selected proxy. Count zero predictions as unsupported.
Also compare with expected random withholding of the ensemble-mean internal
sign at the same reporting count. No proxy may see reference values.

Use unweighted system averages plus pooled counts. Descriptive 95% percentile
intervals resample whole systems 10,000 times with seed 46001, paired within
cohort. Report undefined denominators as missing, with support. Pilot targets
on the fresh cohort: mean useful recovery ≥50% and mean unsupported share
≤10%, with all systems evaluable. These are design thresholds, not clinical
or policy tolerances. Claim incremental selection value over a proxy only if
the paired lower bound for its unsupported share minus the consensus share
is above zero. Distinguish the separate three tests; no multiplicity claims.
No panel generalization, causal or hypothesis-confirmation claim.
