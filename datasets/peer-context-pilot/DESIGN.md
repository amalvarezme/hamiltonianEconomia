# Peer context pilot · locked comparisons

This standalone second pilot tests a single change to the previous experiment: information
available to each model. It does not introduce a Hamiltonian or claim unseen-country transfer.
Use the same 19 countries, separate h=1 and h=4 windows, seed pairs, GRU and Transformer,
C0/C1/C2/C3, training, selection, masks for breaks and 2024–25 evaluation as the
[first pilot](../peer-coherence-pilot/README.md). The same targets have been explored;
this is retrospective development, not an independent confirmation.

**Primary:** h=1, exact training C3, both encoders reported separately, equal country
weight. Also report the free, post-projected and soft arms, and h=4. Compare unemployment
MAE in percentage points on identical country–target–seed rows. Report accounting violations
and participation and employment errors as safeguards. No hyperparameter search on these data.

**Design:** all eight combinations of Q (known target-quarter one-hot), I (country one-hot)
and E (eligible lagged economic variables plus observation masks). For each factor, report
the average of four paired on-minus-off contrasts over the other factors. Negative is better.
These are predictive ablations, not causal effects. The fixed country ID represents persistent
heterogeneity, not a measured institution. A full block that helps relative to the base
need not help over QI. Compare QIE with QI and QI_masks, plus each value added alone to
QI_masks. All these controls see the identical set of availability indicators.

External observations are attached to the quarter *before each input token*, never the
target quarter. Drop cross-break lookbacks. For growth rates use (value / 10), for advanced
education use (value − 25) / 25, each clipped to ±3. Absent values use neutral zero with
a separate observed flag, not imputed economic readings. No statistical normalization on
future dates. Series enter only with at least 10 economies represented and 50% of historical
training tokens observed at each horizon. A token is an occurrence within an eight-quarter
window, not an independent observation. Coverage of validation/test does not determine
admission. Historical releases are not reconstructed; the lag does not guarantee publication.

A zero-initialized bias-free linear context adapter shifts the existing 16-dimensional
embedding; keep the same parameter count and mask absent factor channels in every run.
The base must reproduce the frozen forecasts. All neural fits share the same 40-epoch budget,
initialization per seed and validation criterion. The original statistical references are
unchanged anchors, not controls with the extended covariates. Never retune on these results.
