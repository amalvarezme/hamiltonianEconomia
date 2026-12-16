# IA-HLN · a two-input neural forecast pilot

Standalone exploration, not managed proposal or experiment evidence. From the project root:

```sh
P=implementations/peer-coherence-pilot/.venv/bin/python
$P -B -m unittest discover -s datasets/ia-hln-pilot -v
```

## What is constrained

A GRU or one two-head Transformer encoder block processes only completed history.
All eight (or four) tokens are known at forecast origin. The forecast is a residual
on an explicit baseline. Both encoders use width 8, not equal parameter counts.
The four-dimensional latent memory starts at zero each window. For an input pulse
u and midpoint m=(z'+z)/2, the update is z'-z=(J-R)m+u. The skew J and diagonal
positive R give the exact storage balance for H(z)=zᵀz/2:

    H(z') - H(z) = -mᵀRm + mᵀu.

This is a latent stability bias, not utility, a physical law or proof that a worker
transition has been learned. This linear contraction can also be represented as
a discrete state-space model. The free control learns a direct transition; the
damped control removes J. Equal width does not imply equal effective freedom.

The observable pulse affects P and U (and E for the unclosed control). A separate
input acts only on the U readout through the same propagator: each signed flow
contrast multiplies a learned pulse. The sum is equivalent to linear superposition
with channel-specific readouts. Neither coefficients nor attention receive signs.
Conditioning on the entire observed window, the four lag contributions are exactly
wᵢsᵢ before rate clipping. They are not causal effects or attention weights.

For any withheld signs allowed to range independently over ±1, the extrema of
the correction are the known sum ± the sum of missing absolute coefficients.
Take the endpoint closest to zero if both have the same strict sign; otherwise
abstain (zero correction). This is a conservative policy, not a minimax forecast
or a confidence interval. Unknown national signs never become zero-valued labels.
The exact decoder computes employment E=P(1-U/100) with rates in percent.

During linked training, the robust loss mixes observed triplet MSE with the mean
over four single-lag deletions of the worse endpoint MSE. Each endpoint pair is
a stress scenario, not an estimated distribution. At fixed P the decoded rates
are affine in clipped U, so the worst squared loss occurs at an endpoint.
A constant correction and +0.1s₁−0.1s₂ with the same intercept fit equally at
s₁=s₂=1, but only the latter changes by 0.2 pp when one sign reverses.
The loss can reward ignoring flows: a no-port model is a necessary control.

## Reproduce locally

Use the same CPU environment as [the preceding pilot](../flow-value-poc/README.md).
No downloads. The CLI takes one **new** directory. From the root, after setting P above:

```sh
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
D=datasets/ia-hln-pilot
tmp=$(mktemp -d)
"$P" -B "$D/pilot_ia.py" "$tmp/replay"
diff -qr "$D/Results" "$tmp/replay"
```

[Settings](settings.json) · [runtime and actual split sizes](Results/run.json).
Three seeds (801–803), CPU float64, 24 full-batch Adam epochs, 0.005 learning rate.
Select minimum validation mean squared triplet error, without sign masking, per fit.
The encoder output feeds two separate affine 8→4 maps scaled by 0.1. The attention
block has two heads, feedforward width 16 and no dropout. Both have learned positions.
No hyperparameter sweep. National GRU/attention: 864/1,032 parameters registered
(including the unused sign head). Linked: 664/832. These are not the earlier
in-memory single-module probes: data splits, anchors, targets and architecture differ.

**National rates.** [Frozen panel](../peer-coherence-pilot/DATA.md) and
[controls](../peer-coherence-pilot/CONTROLS.md) via the existing
[rates.prepare](../flow-value-poc/rates.py). Eight historical quarters of rates
relative to the origin-only anchor, country and calendar indicators, lagged CPI,
FX and industry growth, advanced education share and availability masks.
Vacancy coverage is too limited for this shared input. The base is the joint
projection preserving the B2 unemployment forecast. No linked-flow inputs,
pseudo-labels, sign loss or transferred European coefficients. Thus the national
model tests **only the observable channel**, even when some other source has
similarly named countries. Equal country weights within each split. Test:
19 economies × 8 quarters (2024–25). Revised data, not a real-time simulation.

**Linked samples.** The full dual-input model is trained separately using
[eligible quarterly counts](../international-labour-flows/EUROPE.md) for the
20 economies complete in 2023–25. This retrospective coverage criterion can
select more stable providers. Require four consecutive past tables and the target.
Fit through 2020 from 2015, validate 2021–22, evaluate 2023–25. No country held
out; observations equally weighted. Targets and carry baseline use destination
shares. Inputs: centered destination P/E/U, origin-minus-destination E and U
shares, quarter and four previous signs of EU+UI+IE−UE−IU−EI (E employment,
U unemployment, I inactivity). Rates use P=100(E+U)/total, employment rate
100E/total and unemployment rate 100U/(E+U). No target table enters the history.
Observed zero contrast is a tie, not a missing label. The sign-deletion stress
set allows both signs independently; it is not a joint survey error model.
OLS predicts the change in U from the last P and U, those two share differences,
quarter effects, year-ago minus last U and an intercept, using training rows only.
Neither these MAEs nor the implied margins are national headline forecasts.

**Arms.** ph is the proposed midpoint model. free changes only the propagator;
damped removes rotation. unclosed uses the same pH memory but learns all three
rates directly; post reconciles that same output by the existing nonlinear
projection. masks retrains with economic values centered and availability
intact. no_port retrains without signs; erm keeps signs without robust loss.
Linked strength is 0.25 except for erm/no_port. Compare observed signs against
withholding the latest or all four signs **without refitting**. All-hidden
abstention leaves the observable prediction, not necessarily the anchor.

## Read the evidence

- [National scores](Results/national/scores.csv) and [comparisons](Results/national/comparisons.csv):
  GRU ph MAE **0.31971 pp**, Transformer ph 0.32900, B2 0.32441, damped seasonal
  B3 0.32865. GRU ph improves over B2 in 12/19 economies. Unclosed GRU violates
  the identity beyond 0.002 pp in 97.59% of predictions; ph and post both
  eliminate violations. GRU post MAE 0.32128 and free 0.32189. This is not
  evidence that exact learning is necessary for coherence.
- Paired MAE differences average absolute errors over seeds and countries per
  date. Existing circular bootstrap: 5,000 draws, four-quarter blocks, seed
  1731+1, one-sided 95th percentile; exploratory margin 0.020 pp. GRU ph upper
  bounds vs B2 +0.00087, unclosed +0.00029, post +0.00072, B3 **+0.02325**.
  Transformer vs B3 +0.02741. Neither clears every comparator. Only eight test
  dates and previously inspected data: not confirmatory, no multiplicity control.
- [Colombia](Results/national/countries.csv): GRU ph 0.79152, attention ph
  0.92452, B2 0.77173 and B3 0.68447. GRU ph beats B2 in Brazil, Chile,
  Uruguay and the Dominican Republic, not Mexico or Colombia. The
  [frozen perturbations](Results/national/sensitivity.csv) report full minus
  centered-feature U, keeping masks and weights fixed. GRU mean absolute
  responses for Colombia: CPI 0.03874, FX 0.01088, education 0.00587 and
  industry 0.00276 pp. Nonadditive, not a feature ranking by causal effect.
- [Linked scores](Results/linked/scores.csv) and [comparisons](Results/linked/comparisons.csv):
  observed ph GRU/attention 0.42591/0.40336 pp, both behind OLS **0.33409**.
  Robust training slightly improves on erm, yet hiding every sign at inference
  gives 0.42325/0.39614; retrained no_port gives 0.42566/0.40123. The directional
  input has no demonstrated predictive advantage. Test a stronger *common*
  anchor on unseen dates before making a gain claim. No Hamiltonian-specific
  superiority, causal identification or originality clearance follows here.

In each folder, fits.csv gives selected checkpoints by epoch (not model files),
controls.csv the statistical predictions and predictions.csv the triplets.
port_pp is the decoded U change against the same frozen zero-port forecast;
width_pp is the pre-clipping range. Both refer to the underlying unclosed
network for post and are structurally disabled nationally, not measured zeros.
All reported MAEs average per-seed errors, not the error of an ensemble.
