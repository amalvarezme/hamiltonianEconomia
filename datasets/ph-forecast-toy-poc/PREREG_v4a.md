# v4a — analytical checks of the r07 output decomposition

2026-12-12. Local design freeze before the v4a calculations. The linear sign
reversal was already known from r07; it is a regression check, not a discovery.
This is a mathematical audit, not a fitted experiment or a test of H1–H3.
No data, training, random seeds, tuning, model selection or remote runs.
Append amendments, never replace a failed criterion.

## Common design

Use [r07](../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r07.md),
Eqs. 3, 7 and 8. Start at zero. All 16 coalitions of four constant unit
inputs versus zero, fixed history. Evaluate (months, substeps/month) =
(1,1), (6,2), (12,4); use the implicit midpoint solution, with no iteration,
and the actual substep length. No comparison across horizons at fixed mesh
is intended. Use the midpoint discrete gradient for the decoder, its ordinary
gradient at zero displacement. Compare subset Shapley with an independent
average over all 24 orders. Keep the signed resistance term negative in the
field, not necessarily in the output. Compute the output from the final state,
not by summing channels. Record the state residual projected through the
decoder and the decoder chain-rule defect separately.

## Fixtures and predictions

1. **Fixed linear structure.** Use the r07 example, including its four ports
   and linear decoder. For a specified constant A, known positive definite
   energy matrix M, fixed coordinates and constant J and R, prove uniqueness
   of the split. Compare each driver's Shapley terms to a single-driver
   midpoint response (superposition). When M is allowed to vary between
   diag(1,1) and diag(1,2), reproduce the published one-step values and the
   driver 1 interaction sign reversal at all three horizons.
2. **Fixed energy, state-dependent structure.** Set H(x) = xᵀx/2, Kx =
   (−x₂,x₁), a = ±1/2, b = a/(1+xᵀx), J = b(xᵀx)K and
   R = I + b[(Kx)xᵀ + x(Kx)ᵀ]. Evaluate matrices at each midpoint.
   Use port columns (1,0), (0,1), (1,−1), (0,0) multiplied on the left by
   diag(1, 1 + tanh(x₁)/2). Decode c(x) = x₁+x₂+x₁³/10. Cycle the column
   labels through all four shifts. Prove strict dissipation and test whether
   the two factorizations agree on trajectories, output, grouped internal
   effects and forcing, yet disagree in sign on at least one active
   interaction per horizon and shift. Check the null and permutation symmetry.
   This smooth analytical family is not assumed to be exactly representable
   by a particular finite neural network.
3. **Residual control.** For fixture 2, first column only, positive a and one
   unit step, perturb the solved endpoint by (+0.01,0). Recompute all terms.
   Omitting the residual must break closure by more than 0.001; including
   it must restore closure. Separately replace the decoder discrete gradient
   by the ordinary midpoint gradient on the unperturbed step. Its nonzero
   chain-rule defect must also exceed 0.001 in magnitude and restore closure
   when included.

## Rules fixed before calculation

Use double precision, absolute tolerance 1e−10 for all identities, nulls,
permutation and reference comparisons and 1e−8 for a material sign. Require
all unperturbed state, decoder and energy balance errors below tolerance.
Withhold a term if two admissible signs conflict beyond the sign threshold
or the range exceeds 1e−8. Do not assign a true sign to an ambiguous pair.
Count material sign conflicts separately from width-only flags. Check that
the fixed linear control reproduces its known signed terms, not that it
predicts ambiguity from data. Report any failed check. Passing this finite
audit neither identifies an arbitrary network nor validates abstention at
matched coverage. No v4b launch is part of this check.
