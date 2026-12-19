# v4b.4 — partial identification under a union of representations

Frozen 2026-12-12 (Bogotá), before generating any v4b.4 data. Local synthetic
audit for r07. No target fitting, search, remote execution or panel data.
Append any amendments and keep failed criteria visible.

## Frozen experiment

Reconstruct the six v4b.2 fits with the unchanged v4b.3 replay gate (all
source scores and per-fit RMSEs within 1e−8). Check the v4b.3 runner hash
against its results. Use 16 fresh independent v4b.3 System draws 44800+i
and generate 128 origins each with 44900+i, i=0,...,15. Same zero-reference
16-coalition games, six months of scalar history, three active inputs,
one null, half-month midpoint steps, months 1/6/12 and four excitation
levels as in v4b.3. No replacement draws. One local CPU thread, 15-minute
limit, include first timed fit. Fail on nonfinite scores, nonconvergence
or numerical discrepancies >= 1e−8. Systems, not cells, are the sampling
units. Everything is conditional on a single frozen source ensemble.

## Reporting sets (fixed H)

Use the original S, directional D and localized L perturbations of v4b.3
with independent coefficients in [−0.8,0.8] **within** a family. Declare
the direction in D to be the observed coordinate (1,0) for both the fitted
and reference games. This avoids using unknown target parameters; unlike
v4b.3 it is not a direction read from the simulator. Keep the other gates
unchanged. These are alternative families, not simultaneous additions.

For each driver, horizon and fit, compute canonical signed interaction SHAP
j and the slope SHAP b for each gate, keeping each coefficient fixed over
all time steps and coalitions. Each family gives the exact interval
[j−0.8||b||₁, j+0.8||b||₁] by linearity. Intervals share j within each
fit; the union takes the largest radius, **not their sum**. Take the hull
over fits (a conservative envelope, not a confidence interval). Compare
S alone, D alone, L alone and U = S ∪ D ∪ L. Report a positive sign only
if lower > 0.01, a negative sign only if upper < −0.01, else withhold
that internal explanation. Never withhold the forecast or total output
SHAP on this basis. No threshold adjustment on target systems.

## External family X (never used to form reports)

Stress the known-energy assumption with a new, continuous energy shear:
M(t) has ones on its diagonal and t off diagonal, −0.4 ≤ t ≤ 0.4.
For B(z) = ωK − diag(r₁,r₂), decompose B(z)M(t)⁻¹ into skew J and
negative symmetric −R. Keep coordinates, port map, output and input paths
fixed. The energy is now zᵀM(t)z/2. The state field is unchanged, as is
the midpoint update; prove positive definiteness of R over the full range.
Use one global t per representation. At z=(u,v), d=(r₂−r₁)/2 the first
interaction component is −(ω+td)(v+tu)/(1−t²). Apply Shapley to the three
numerator coefficients. Evaluate endpoints and all interior stationary
points, not just endpoints. Check against a grid and direct factorizations.
This tests a misspecified energy assumption, not a fourth fixed-energy gate.

## Endpoints

- Primary reference: true U. External references: true X alone and the
  expanded U ∪ X. Use independent NumPy simulator trajectories, all 24
  insertion orders and explicit gate corners for the reference. Cross-check
  the canonical attribution and S against the existing Torch game. Never
  feed true states, oracle intervals or reference labels to the screens.
- Classify reference intervals as stable (materially one sign), ambiguous
  (both signs exceed 0.01 in magnitude), or unresolved. Count unresolved
  separately. Across active cells report fraction released, ambiguous
  leakage (fraction of ambiguous cells released), correct stable retention
  (correct releases / stable), wrong stable signs, unresolved releases,
  and fraction of entire reference intervals contained in fitted envelopes
  (1e−8 tolerance). Report the fraction of released claims unsupported by
  a stable and matching reference, distinguishing unresolved from errors.
  No denominator means not estimable, never zero.
- Against S, count ambiguous releases prevented, correct stable reports
  lost, wrong stable reports removed and unresolved reports removed. Report
  both totals and unweighted system means. Report paired 95% percentile
  intervals for differences in release, leakage and correct stable retention
  by resampling whole systems 10,000 times (seed 45001). Report denominator
  support. A subset can reduce leakage just by withholding more.
- For fair ranking, retain exactly the number of U releases per system
  from the most confident S releases (confidence max(lower,−upper), fixed
  index tie break). Compare unsupported share with U on U and U ∪ X.
  Claim an advantage only if the paired interval for matched-S minus U
  unsupported share is strictly positive on both, with all systems evaluable.
  Also give horizon-specific counts without re-ranking. Quantify reference
  sensitivity by counting true U-stable cells that lose stability in U ∪ X
  and the fraction of these that U actually released. No claim of universal
  identification, guaranteed coverage or real-data validity.
