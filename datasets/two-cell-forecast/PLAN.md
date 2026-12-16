# Before the first C2 network run

Exploratory, including already inspected test dates. No external publication.
Reuse the linked IA-HLN split (train 2015–20, validation 2021–22, evaluation
2023–25), replacing carry by **the same fixed training-only OLS** for all arms.
Inputs are the same four margin histories through t and target quarter indicator.
Each 3×3 normalized flow table into t is privileged during training, masked at
deployment; never query a cell of the table into t+1. Training includes complete
tables, so this does not solve learning from a country with no flow labels.
No linked quarterly Colombian labels. Preserve the national model separately.

Use both original encoders with the previous storage update to produce a margin
residual and four interaction coefficients, not signs. Compare exact radius
regularization with none, squared readout contribution, direct transition,
no skew, and no flow. Training is full-score MSE plus penalty; validation minimizes
two-cell midpoint MAE (complete-score MAE for no-flow, the same value).
Use fixed seeds, strengths and epochs from protocol.json. Fit separately by
architecture, not on the test set. No tuning based on this evaluation.
The primary mechanistic reference holds the same fitted score fixed, never
lets a selector change it, and reports both pre-query diameter and realized
width versus the best fixed pair in hindsight, a best validation pair, adaptive
whole row or column, fixed U column, uniform random expectation and coefficient
magnitude. Record the input-limited predictor separately from a clairvoyant
minimum-width comparator which sees all cells.

Primary criterion: reduce mean worst-case ambiguity versus the best constant
pair, with exact coverage of the **full model** and nonzero flow responses.
Check actual reconstruction error and actual future MAE separately. A smaller
bound alone is not forecast skill. Compare paired one-sided 95% upper loss
differences against the full score and OLS with the earlier exploratory
0.020 pp rule; report failures. No claim of prospective inference.
Evaluate a fixed reweighting functional as a model-independent stress, including
the rounded historical Colombian table as an illustration, not validation.
For separate Colombian quarterly stocks only simulate the pre-query question
under hypothetical common-cohort margins, without generating labels.

## Implementation and replay

Run in the existing local CPU environment at the repository root; no downloads.
The output argument must be a new directory. This is a standalone study, not a
managed experimental revision.

```sh
D=datasets/two-cell-forecast
P=implementations/peer-coherence-pilot/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$P" -B -m unittest discover -s "$D" -v
work=$(mktemp -d)
"$P" -B "$D/run.py" "$work/new"
diff -qr "$D/Results" "$work/new"
```

As in [IA-HLN](../ia-hln-pilot/README.md), process four linked margins with the
width-eight GRU or attention block, using the same midpoint transition and
observable pulses. Add latent readout 3 (index 2) to the fixed OLS prediction.
Instead of multiplying the four port impulse coefficients by signed cycles,
multiply by 100 and assign to EE, EU, UE, UU in that order. The last row/column
of W are zero. The coefficients summarize a window; they are **not** four
independently observed lag flows. Center the single table into the forecast
origin by subtracting r cᵀ. The conditional coefficient on each table entry is
known before querying. The accounting reference instead uses the derivative of
the headline rate evaluated at the last linked destination c, toward Fᵀ(c/r).
It is a slope on the published composition, not a causal recovery rate.

The certified arm penalizes the squared exact radius. The plain arm has the same
query policy but no penalty. The ridge control penalizes squared flow contribution,
not all parameters. The free and damped transitions include the same radius loss;
no_flow discards the flow term. The midpoint is used without clipping. This
readout forecasts U only, so it cannot establish improved triplet coherence.
The measured budget is two cells of a table, not two survey questions, records
or a legal disclosure guarantee. Many real agencies release tables jointly.

Files: scores.csv has prediction-level endpoints and realized forecasts for
the optimal pre-query design. budget.csv compares frozen scores and uniform
expectations for each seed and policy. summary.csv uses the prior date-block
bootstrap, averaging errors over countries/seeds first. historical.csv uses the
nine overlapping strata from [Colombia](../international-labour-flows/COLOMBIA.md)
and normalizes rounded masses; scenarios.csv contains no imputed cells or targets.
