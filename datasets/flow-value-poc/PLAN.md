# Flow value · exploratory decision rules before running the new rate models

The models use former development data, not a fresh confirmation. Earlier results
informed the anchor, splits and hypotheses below. No SARIMA tuning, model selection,
bootstrapped significance claims or further modification on the test years.

## Rate experiment (national estimates)
- Reuse the first pilot's 19 countries, eight-quarter windows including flagged-break
  rules, equal country weights and embargo: through 2021 / 2022–23 / 2024–25 by target,
  h=1 primary (eight dates), h=4 sensitivity (five dates). Retrospective snapshots.
- Recompute the earlier B0–B4 at every origin. Choose B2 (dynamic regression with
  SARIMA errors) at one quarter, B3 (damped seasonal increment) at four, based on prior
  work. These are horizon-specific references, NOT an ex ante choice on virgin data.
  Also forecast P and E using the same procedure with target and predictors permuted.
  Retain U; solve for the closest feasible P and E in squared pp. This is an essential
  zero-correction control, not an effect of machine learning. Include non-linear
  projection without protecting unemployment as a second reference.
- Learn additive residual corrections to that coherent reference. Identical nonlinear
  heads, seeds 801–805, full-batch AdamW, 40 epochs. Training and validation score all
  three original rates. Use the checkpoint with lowest unpenalized validation loss; never
  use test labels for fitting, scaling, features or checkpoint selection. Only known
  history, quarter, lagged macro/education and missingness; no country privilege.
- Compare the same free model, a post-fit nonlinear projection, a soft identity penalty
  and an exact decoder. Compare no extra penalty, isotropic shrinkage, stationary-energy
  inspired storage cost and a permuted metric on the same exact model. The cost is H of
  a correction in E/U/I shares about the reference; it is not proof of economic energy,
  a learned port-Hamiltonian ODE, or a way of identifying flows. Test H against **both**
  isotropic and permuted controls before attributing a benefit to its geometry.
- Reuse the four verified inputs and one-quarter release buffer from pilot 2. Missing
  values have a mask, not a replacement measurement. Evaluate an information-mask
  control. Job vacancy **sensitivity only** with masks versus values on the same grid;
  MKD is the only country with a recent comparable rate, no vacancy imputation for COL.
- Guard for U: absolute operational tolerance delta=0.020 pp, correction radius 0.015 pp
  (75% of tolerance); illustrative, not a regulator's utility threshold. Use h-specific
  anchor and identical corrections, with and without the guard. Re-close the identity.
  Report loss differences, projection sizes, cap frequency, full reference set and per-
  country effects. Fewer violations than free (0.002 pp rounding threshold) and a paired
  one-sided 95% upper MAE difference below delta are the jury screen per reference.
  Report previous 5% relative screen too; avoid independent-seed inference.
- Primary conceptual contrast: guarded energy vs its reference and matched alternatives.
  A triangle inequality or zero correction **cannot** count as improved forecasting.
  Explanations decompose model outputs, not causal policy effects. Report dispersion across
  seeds, an exact reconstruction check, and results without the four economic values.
- Separate studies of frozen circulation forecasts on matched cohorts and identification
  bounds under closed populations do not train this rate model or supply missing Colombian
  transitions. A 2026 confirmatory release is outside scope.
