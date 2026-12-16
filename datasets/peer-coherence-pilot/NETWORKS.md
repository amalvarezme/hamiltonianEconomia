# Neural forecasts and accounting coherence

`networks.fit_predict(kind, arm, seed, x, y, weights, val_x, val_y, val_weights,
test_x, epochs, penalty)` predicts participation (P), employment (E), and
unemployment (U), each in percentage points. Each input has eight quarters
ordered oldest to newest; train and validation targets and row weights are
supplied by the runner. Test labels are not inputs, and no test features enter
training or checkpoint selection. Fit each horizon separately.

## Matched training

Within a model and seed, all training arms share initialization, dimensions,
batch order, and optimizer. Both models use a linear 6-to-16 token embedding,
the latest token state, and a 16-to-3 delta head. Each token combines fixed
rate scaling (`(x - [50, 50, 10]) / [20, 20, 10]`) with differences from the
latest rates divided by five. The GRU has one recurrent layer; the Transformer
has one encoder layer, two attention heads, learned positional vectors, a
32-unit GELU feed-forward layer, and no dropout. All eight tokens are
observed at the forecast origin; encoder attention does not require a causal
mask within that window.

Train on CPU with one full-batch AdamW update per epoch (learning rate 0.005,
weight decay 0.01). The supervised loss averages the three squared rate
errors at each row, then applies the runner's equal-country row weights.
Use a fixed 40-epoch budget and penalty coefficient 1.0 for the pilot rather
than selecting them on test performance. The restored checkpoint is the
earliest epoch attaining the lowest supervised validation loss, without the
coherence penalty, in every arm. Histories give the training objective from
the update and the supervised validation loss after the update at each epoch.

- **C0, free:** add predicted deltas to the latest observed rates and clip
  each coordinate to [0, 100]. The rates need not satisfy the identity.
- **C1, reconciled:** call `reconcile(C0_predictions)`; this is inference only,
  not a separately trained model.
- **C2, soft:** same predictions as C0 given the same weights, with
  the country-weighted squared residual `(E - P * (1 - U / 100))²` added to
  the training objective with the specified coefficient. Both loss terms use
  squared percentage points.
- **C3, exact:** project the raw three-channel delta orthogonally onto the
  tangent of the accounting surface at the latest P and U. Add its P and U
  components to the corresponding latest rates, clip to [0, 100], and compute
  E using the nonlinear identity. All three observed target rates still
  contribute to the supervised loss; no noisy observed target is replaced with
  an accounting-derived value.

## Why the C1 search is global

Write a raw prediction in fractional units as `(a, b, 1-c)`, and parameterize a
feasible point by `(q, q*t, 1-t)`, `0 <= q,t <= 1`. Squared Euclidean distance
in fractional units has the same minimizer as in percentage points. For fixed
`t`, minimizing over `q` gives `clip((a+b*t)/(1+t²), 0, 1)`. The remaining
one-dimensional minimum is at an endpoint or a zero of the derivative. The
interior branch gives the degree-five equation
`(t-c)*(1+t²)² + (a*t-b)*(a+b*t) = 0`; the two clipped branches are quadratic
and contribute one stationary candidate each. Transitions have continuous
first derivatives. The implementation compares every in-range candidate,
with participation optimized at each one, so it does not depend on an initial
guess or convergence to one local solution.
