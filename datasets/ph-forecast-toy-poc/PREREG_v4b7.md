# v4b.7 — calibrating abstention by input port

Frozen 2026-12-12 (Bogotá), before fitting or evaluating v4b.7. Local
synthetic r07 diagnostic only. No real data, target fitting, threshold
adjustment on test systems or remote execution. Append any deviations.
This tests a pilot risk target, not a distribution-free guarantee.

## Independent blocks

Five blocks b = 0,...,4. Reuse v4b.6 **main** unrotated nonlinear readout
and state-dependent gains. Within each block, train six new networks with
the v4b.6 fit settings on one independent sample of 2,048 origins from the
same source law. Use 64 separate source validation origins to rank models
by scalar forecast RMSE. Keep all six for the unchanged U fine gate and
unanimity baseline. Set base = 48000 + 1000b. Use base, base+1 for source
train and validation, base+10,...,+15 as neural seeds. For calibration
draw 12 target systems with seeds base+100+i and paths base+200+i; for
test use base+300+i and base+400+i, i = 0,...,11. Each has 64 fresh origins
with the original excitation levels and horizons 1,6,12. No system or
sample is shared across blocks. Reuse the frozen architecture and make
no choice using prior blocks' test results. Time the first included fit;
single-thread float64 CPU, stop if projected local runtime exceeds 15 min.

For each game call the existing 16-coalition discrete decoder procedure
and the independent NumPy 24-order oracle. Keep the existing solver,
energy, efficiency, decoder and reference gates at 1e−8, with no failed
model replacement. Each player's label maps back to its physical port.
Only the active cells where U abstains are eligible for internal-sum
fallback. Preserve fine decisions; do not use the oracle to define eligibility.
Use the known-null fourth port as a separate negative control for the
fallback policies, never to tune the common rule. These synthetic labels
would not automatically be available for calibration on a real labor panel.

## Rules fixed in advance

- Baseline: v4b.6 unanimous material sign of signed J plus signed resistance
  within each of six fits (threshold 0.01).
- Candidate rules: take the top k = 3, 4, 5 or 6 fits by source validation
  RMSE; require q votes for the same sign with q a strict majority through k.
  Each vote must exceed the absolute threshold 0.01, 0.025, 0.05, 0.10,
  0.20 or 0.40. A material sign of the reference is strictly beyond ±0.01.
  A contrary or near-zero reference counts as unsupported. Require agreement
  on a sign, not just a large average. No reporting if no candidate qualifies.
- Select once across the three active ports (pooled) and separately within
  each port (stratified, including the null as a diagnostic). Rank by maximum
  number released on calibration, ties by lower risk screen, larger k, larger
  q, then larger threshold. Freeze choices before generating block test data.
- For candidate counts (u_s unsupported, n_s released) on each calibration
  system, r = sum(u_s)/sum(n_s). With B=12 systems use
  SE = sqrt[B/(B−1) × sum((u_s−r n_s)²)] / sum(n_s).
  Require r + 1.645 SE ≤ 0.10 and at least 10 releases on each calibration
  system. The screen is a heuristic accounting for clustered observations;
  it does not correct for searching many rules. Test risk is the endpoint.
  A null policy withholding all has undefined risk, not zero.

## Endpoints

For every rule report eligible, released, correct, opposite and near-zero
counts; coverage (released/eligible), useful recovery (correct/eligible) and
unsupported share (opposite plus near-zero / released). Retain all test
counts by system, physical port and horizon. Report fine and joint coverage
separately. Compare at equal reporting counts with mean internal magnitude
within each test system and port. No target labels for ranking.

Primary: for port 2, stratified mean useful recovery ≥10% and mean risk
≤10%, with releases in every block. Require higher mean recovery than
unanimity. Also test whether every block stays within 10% risk; report
violations rather than hiding them in the mean. For ports 1 and 3 check
mean risk ≤10% and whether mean recovery falls by more than five percentage
points versus unanimity. Check aggregate recovery ≥50% and mean risk ≤10%.
No across-port reliability claim if a port lacks releases or misses its
risk target. Report test systems exceeding 10% risk separately.

Aggregate counts inside each independent block before forming ratios, then
average blocks equally. Show all block results. Use descriptive paired
percentile intervals (10,000 whole-block resamples, seed 53501) for
recovery differences; five blocks are not a population guarantee. Never
interpret absent releases as evidence against a driver's importance.
