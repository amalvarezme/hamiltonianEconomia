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
