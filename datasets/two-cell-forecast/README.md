# IA-HLN-C2: which two worker flows preserve a neural unemployment forecast?

**Scope.** A methods prototype and a falsifiable finding, not a claim of world
priority. Fix the last linked table's margins and ask for two cells before
seeing either. How faithfully could the model with access to all nine entries
be reproduced? Does the answer also lower next-quarter forecast loss?

[Proof](THEORY.md) · [Design, settings and replay](PLAN.md) ·
[Forecast scores](Results/summary.csv) · [Policy comparisons](Results/budget.csv) ·
[2026 stress](LATER.md) · [Closest results and novelty limits](PRIORITY.md).

## Candidate contribution

The neural network writes a context-dependent **linear response to the hidden
table**. The context is nonlinear but cannot see that table's interior. The
architecture thus has two exact operations that a general nonlinear readout
does not inherit: a six-candidate, differentiable-almost-everywhere computation
of the worst score diameter for each pair *before* acquisition, and a sharp
reconstruction interval *after* acquisition. The minimum radius also serves
as a training penalty. The theorem applies to the response layer, independent
of whether the temporal encoder is port-Hamiltonian. The experiment isolates
the layer from the penalty and the backbone.

E = employed, U = unemployed, I = inactive, first letter = origin. For example,
querying EU and UU reveals the IU cell too, by the known U margin. All pairs
cost two entries. The new policy can instead choose two unrelated entries.
The 3×3 table has four degrees of freedom before querying. We are **not**
reconstructing every flow or the causal mechanism behind unemployment.

## Results in percentage points

Each row averages over origins and three seeds. The benchmark selects its
best single pair separately per fitted model to minimize mean pre-query
diameter, even allowing knowledge of the test contexts. The proposed selector
uses only the current margins, history and frozen weights. Percentages below
are ratios of means, not mean percentages. These are *diameters*, not errors.

| Linked targets | Certified encoder | Best fixed | Selected | Reduction | Realized width, fixed → selected |
|---|---|---:|---:|---:|---:|
| 240, 2023–25 | GRU | .03790 | .03139 | 17.2% | .02218 → .01962 |
| 240, 2023–25 | Transformer | .06657 | .03470 | 47.9% | .03107 → .02141 |
| 59, 2026 Q1–Q3 | GRU | .04296 | .03681 | 14.3% | .02366 → .02227 |
| 59, 2026 Q1–Q3 | Transformer | .06455 | .03685 | 42.9% | .02812 → .02174 |

Weak pre-query dominance is **by construction**. Its size, strictness, and
realized width are empirical. Both certified arms also beat a context-aware
choice among *all* whole rows or columns in mean pre-query diameter, e.g.
.03470 vs .05975 for attention in 2023–25. The frozen full-flow scores lay
inside all computed intervals. This checks the implementation, not calibration
to future truth. Mean absolute full-score reconstruction error can be *worse*:
attention .00356 vs .00293 fixed in 2023–25 and .00409 vs .00261 in 2026.
A minimax result is not an average-case result.

| Linked target MAE | OLS | Certified GRU | Certified Transformer | Free dynamics GRU + same budget loss |
|---|---:|---:|---:|---:|
| 2023–25 | .33409 | .33627 | .33601 | .32982 |
| 2026 Q1–Q3 | .40542 | .41141 | .40034 | .39554 |

For certified GRU and attention the 2023–25 one-sided upper differences
against OLS were +.00358 and +.00918 pp, below the exploratory .020 threshold.
Only 12 dates, previously seen data and multiple comparisons; no confirmatory
claim. All 2026 numbers are descriptive. Do not mix these linked outcomes
with official national rates or attribute gains over the first pilot solely
to C2: that pilot used a different anchor. The free arm is a comparison, not
a prespecified winner. The matched no-flow pH MAEs (.33688, .33676) are close.

**Failed stronger claims.** Always querying EU and UU achieved .32998/.32700
(GRU/attention) in 2023–25 and .40129/.39459 in 2026, lower target loss than
the certified policies despite worse guarantees. The radius penalty did not
uniformly improve over training with no penalty, and the generic ridge control
often reduced diameter further. Setting every flow weight to zero trivially
eliminates uncertainty. The full flow channel actually moved the certified
scores by mean absolute .05435/.08297 pp in 2023–25. Do not equate a small
diameter across different models with better acquisition. Compare the policies
**within** a fixed model. There is no evidence that rotation is indispensable.

## Colombia and the jury

- [Historical table](Results/historical.csv): for the rounded, pooled annual
  ten-city total, the accounting slope selects EU and UU, just like the simple
  U-column rule. Diameter .38007 and realized width .35734 pp. The observed
  slope is .00329, the two-cell midpoint .11475. These are not forecasts or
  quarterly Colombian flows. This is a case where the adaptive choice ties.
- [National scenarios](Results/scenarios.csv): 73 hypothetical consecutive
  stock compositions. The illustrative accounting score selects EU+UU in 50.
  Mean diameter .33084 versus .43766 for fixed EU+UU, and .33366 for the best
  whole row or column per date. The extra gain over that last rule is small.
  **No** linked people, observed answers or prediction labels are inferred.
  For national forecasting with macro variables, education and masks, keep the
  [previous national study](../ia-hln-pilot/README.md) separate.
- Unlike a free costate recursion, a radius can distinguish two equal-fit
  models by verifiable sensitivity to missing transitions. [Theory](THEORY.md)
  gives that example. It is a **measurement** preference, not a universal law
  of hiring. Prediction is supervised. This experiment does not retest joint
  closure, which belongs to the previous pilot. No legal disclosure or actual
  survey-cost benefit follows from simulation on published tables.

## Independent sharpness audit

For any zero-sum triple the positive mass equals its largest absolute entry.
Therefore a feasible table difference has, equivalently, zero margins,
zero queried entries and cell bounds |Xij| ≤ min(ri,cj). In dimension two
independently intersect every pair of active box faces. Add common residual
mass to the resulting positive and negative parts to construct the two
indistinguishable tables. [witness.py](witness.py) does not use the cycle
formula to optimize. It reproduces all 8,640 diameters (240 × 36) for the
certified Transformer, seed 801. The [first witness](Witness.json) uses
Austria's margins at the origin for 2023 Q1 (index 8092). The constructed
tables agree on EI and UU, yet differ by .01843 pp in model score. Their
queried values need not be the realized answers. This is the pre-query
worst case, not two observed Austrian surveys.

Run the commands in [PLAN](PLAN.md) and [LATER](LATER.md), then from root:

```sh
"$P" -B "$D/witness.py" | diff - "$D/Witness.json"
```

**Research decision.** Lead with a measurement-design paper, not a claim
of Hamiltonian superiority. Before any operational deployment obtain the
actual agency's release schedule, rounding and admissible query families.
A new-period test should compare a predictive acquisition policy to the
minimax one at equal cost, reporting both objectives. If full flows are free
and timely, use them: simulated acquisition savings have no operational value.
