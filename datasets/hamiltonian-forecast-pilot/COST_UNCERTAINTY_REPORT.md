# Should the forecast use a cost-uncertain Hamiltonian?
**Decision: do not advance this correction to real data.** The shared-cost training penalty and the post-forecast adjustments are different interventions. On new development families, every post-forecast adjustment chose zero strength. In particular, interval-PMP unemployment MAE was 1.512, 1.584, 1.738 and 1.965 pp for steps 0, .25, .75 and 1.5. It was not a test-set decision.

| Held-out forecast on 48 families | Unemployment MAE (pp) |
|---|---:|
| Accounting / all validation-selected post-corrections (inactive) | 1.452 |
| Generic training regularizer | 1.458 |
| Original fixed-cost PMP training regularizer | 1.468 |
| Forced unit step, generic smoothing | 1.484 |
| Forced unit step, wrong-period placebo | 1.817 |
| Forced unit step, fixed-cost PMP | 2.214 |
| Forced unit step, interval PMP | 1.757 |

The interval rule suppressed 58.3% of component directions before step scaling. An active interval is less damaging than an active fixed cost in this sensitivity, but does not beat leaving the forecast alone. The selected candidate's paired difference vs accounting is exactly zero by construction. Its apparent gain vs the original training-PMP arm reflects *turning the correction off*, not adding economic information. Within the fixed-cost optimal subgroup, the forced interval step was slightly better than accounting (1.068 vs 1.110); it was worse with heterogeneous costs (1.142 vs 1.094) and markedly worse under feedback (3.061 vs 2.153). Subgroup and unit-step results do not override the preregistered screen.

**Separate mechanism probe, not forecast evidence.** On 300 new synthetic draws (seed 917507), supply exact separation hazards and initial unemployment, perturb both generated effort decisions with clipped Gaussian noise (sd .035), then take one step of each correction. This deliberately grants information unavailable at a forecast origin. On optimal trajectories, interval correction reduced unemployment MAE from .761 to .651 pp (fixed cost: .693); on nonoptimizing feedback, it increased error from .603 to 3.063 pp (fixed: 3.956). This is a denoising diagnostic, not a bound, a deployable regime classifier or identification of the cost. The generator cost draw has structural meaning only under the optimizing regime.

**What to test next, still synthetic.** A regime gate must predict compatibility using only information actually released *before* the forecast, e.g. past discrepancies between predicted and independently measured hiring flows when released. Compare against accounting and a non-economic gate with the same inputs and capacity. Charge false activation under feedback against the same overall score and include unknown regimes. If the gate cannot improve paired error on fresh families, retain the Hamiltonian as a diagnostic of behavior rather than a mandatory forecast loss. Do not continue selecting forms on this test.

[Prospective design](COST_UNCERTAINTY.md) · [Frozen development selection](cost-uncertainty-results/frozen-development.json) · [All results including flow errors](cost-uncertainty-results/scores.json) · [Oracle diagnostic](cost-uncertainty-results/oracle-diagnostic.json).

Replay locally from this directory with NumPy: `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B cost_uncertainty.py --output /tmp/new-cost-uncertainty-run` (fresh directory), `/usr/bin/python3 -B cost_oracle_probe.py`, and `/usr/bin/python3 -B -m unittest -q`. Prior pilot and H3 artifacts unchanged; this is not an amendment to the managed r02 proposal.
