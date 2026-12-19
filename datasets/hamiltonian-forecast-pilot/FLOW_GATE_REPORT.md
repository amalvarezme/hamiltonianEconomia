# Can released hiring flows tell us when to use the Hamiltonian?

**Decision: no forecast role for this rule; retain the Hamiltonian as a diagnostic.** The economic gate chose to stay off during fitting, before the independent validation and test partitions were opened for scoring. Its failure is not due solely to a missing hiring indicator: 2,880 of 10,368 held-out origin/view combinations had both a previously issued forecast and a newly released synthetic gross hiring measurement. None received an economic correction. The experiment therefore provides no evidence that the rule recognized either correct or incorrect optimizing behavior.

| Forecast rule | Overall unemployment MAE (pp) | MAE on eligible origins (pp) |
|---|---:|---:|
| Accounting alone | 1.103679 | 0.492147 |
| Gated interval Hamiltonian | 1.103679 | 0.492147 |
| Gated non-economic smoothing | 1.102957 | 0.489546 |
| Gated wrong-period placebo | 1.103679 | 0.492147 |
| Constant-step interval on eligible origins, step selected before test | 1.103679 | 0.492147 |

The last two comparators also selected zero strength. Against smoothing the economic gate's overall error was higher by 0.000723 pp (paired 95% family-bootstrap interval +0.000454 to +0.000994); the difference is very small. The off decision avoided harmful activations in feedback and in the unseen within-window reversal policy, **but made no beneficial interventions either**. The inclusion criterion was not met. Only 72 families are independent, not 10,368 rows.

**Interpretation for the proposal.** The Hamiltonian describes the marginal trade-off between vacancy effort and future unemployment *under the assumed objective*. Use it to diagnose whether observed actions could be consistent with that trade-off, allowing an inconclusive outcome. Do not equate a low optimality residual with forecast accuracy, an identified cost or proof a real market optimizes that objective. The tested one-threshold rule on lagged hiring discrepancies did not turn this diagnostic into incremental predictive value. Do not advance the PMP forecasting arm to real data on this evidence, tune more thresholds on these families, or treat this as a theorem against all labor-market Hamiltonians.

**Scope and reproduction.** This is a local synthetic research result; no real-data evaluation, publication, or managed proposal amendment. [Frozen design](FLOW_GATE_DESIGN.md), [rules and input hashes](flow-gate-results/frozen-rules.json), [scored outcomes](flow-gate-results/scores.json), [paired predictions and activations](flow-gate-results/predictions.csv). From this directory run `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B flow_gate.py --output /tmp/fresh-flow-gate` and `/usr/bin/python3 -B -m unittest -q`. The held-out seed is spent.
