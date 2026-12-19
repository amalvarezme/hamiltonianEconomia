# v4b.6 — nonlinear readout, state-dependent ports and the port 2 gap

Design freeze, 2026-12-12 (Bogotá), before fitting or observing pilot results.
Synthetic r07 diagnostic only. No real data, remote execution, target
adaptation or tuning. Append any deviations. The aim is to challenge v4b.5
under simultaneous changes, not estimate their separate effects.

## Paired setup

Keep the two-state unit energy, midpoint integration (two half steps per
month), scalar observations and input distributions of v4b.2. The source
uses its original rotation, resistance and nominal ports. The 12 new target
systems use the v4b.3 parameter law, seeds 46800+i (i = 0,...,11), with
independent batches of 128 origins (46900+i). Use 2048 source training
origins (46701) and 64 source validation origins (46702). Every system,
including the source, has these modifications:

- Decoder c(x) = x₁ + 0.18 tanh(1.1x₁ + 0.65x₂).
- Multiply every column of G at midpoint z by
  1 + 0.20 tanh(0.9z₁ − 0.6z₂). The null stays null.
- **Main:** keep the original physical ports. **Swap:** exchange input
  slots 1 and 2 in training and testing, including their histories and
  port columns. Same physical paths and outputs, separately retrained;
  undo the permutation for scoring. **Rotate:** retain slots and rotate
  port 2 from (u,v) to (v,−u) in the source and targets. This preserves
  column norm at a fixed state, not the trajectory. Recompute observations.
  Use the same latent starts and physical input draws across conditions.

## Neural estimator

Six initializations 20–25 paired across conditions, with the same
mini-batches per seed. All six count; report validation RMSE, do not select
or replace fits. Learn both coordinates from six (y,w) lags with an MLP
30→24→16→2 and latest-y skip on coordinate 1. Learn a scalar decoder
x₁ + 0.3 tanh(MLP 2→12→1) and port gains 1 + 0.25 tanh(MLP 2→12→4)
on learned constant columns. Retain the v4b.2 canonical learned rotation
and resistance bounds. Fit only on scalar MSE months 1–6, announced
future constant scenarios, Adam batch 64, 300 steps, 0.01 for 225 then
0.003. No states, rates or reference contributions as targets.

Local CPU float64, one thread. Time the first included fit and forecast
remaining cost. Stop on a projected local duration above 15 minutes, any
nonfinite score, nonconvergence or numerical check ≥1e−8. No silent retries.

## Games and reporting

For 16 zero-baseline coalitions per origin keep history fixed and decode
months 1, 6 and 12. Use the r07 midpoint discrete gradient for c, with the
ordinary midpoint gradient at displacement norm ≤1e−12. Account for state
and decoder residuals separately. Check state, energy, output and attribution
closure. Compute each component along the whole trajectory for each coalition;
the constant-port shortcut in v4b.5 is invalid here. Use the independent
NumPy simulator, analytical decoder gradient and 24 insertion orders as
reference; cross-check against a Torch implementation. The four input
players always refer to physical paths despite random label permutations.

Keep the v4b.4 U rule (S, D along coordinate 1, L) applied to interaction
SHAP projected through the decoder discrete gradient. For each family
sum signed slope contributions along the path before taking the radius.
Verify the slope bound against explicit corners. Use only fine abstentions
for fallback. Keep v4b.5's ±0.01 materiality and unanimous within-fit
sum rule. Score the active fallback and the stricter joint internal/direct
sign rule, and separately tally null releases. Do not count abstention as
correct or treat near-zero contributions as materially wrong signs.

## Endpoints

Primary: unweighted mean over fresh main systems of correct internal-sum
signs per fine abstention ≥50%, and unsupported (opposite or near-zero)
per released fallback ≤10%. Require all systems evaluable. Confirm the
exploratory v4b.5 comparator: at the same count among eligible cells per
system, select largest absolute mean fitted internal contributions, report
their signs (zero unsupported). Require the lower paired 95% descriptive
bootstrap bound on comparator minus consensus unsupported share >0 for a
selection advantage. Also report the negative direct and output proxies.

Report pooled counts, per-horizon and physical-port breakdowns, RMSE, output
SHAP MAE, internal MAE on releases, null behavior and the magnitude of the
projected direct contribution. For port 2 compare correct recovery in each
control minus main, and separately on the intersection of eligible cells.
Classify withheld internal signs into conflicting material signs versus a
member within the dead zone without conflict. Report the share of eligible
reference sums that are themselves material. Compare nominal alignment
|∇c(0)ᵀg₂|/(||∇c(0)|| ||g₂||) by condition. Use 10,000 paired whole-system
resamples, seed 46001. Treat directions as informative if the interval
excludes zero. A null swap contrast does not prove order invariance. These
are conditional on one source, not a population of training sets. Do not
attribute a rotation contrast uniquely to the readout or to an economic effect.
