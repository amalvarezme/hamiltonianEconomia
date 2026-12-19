# Hamiltonian compatibility, not forecast improvement

**Result:** the synthetic diagnostic passed its own predeclared screen. A candidate relative cost must explain marginal hiring decisions across two periods and four paths at once. Intersecting the allowable costs makes the claim falsifiable: an empty intersection rejects this combination of dynamics, horizon, common cost and noise tolerance; a wide one is inconclusive. A nonempty intersection is not proof that employers optimize.

| Data-generating behavior (200 paired families each) | Hamiltonian: incompatible / inconclusive / informative non-rejection | Myopic benchmark: incompatible / inconclusive / informative non-rejection |
|---|---:|---:|
| Two-period optimum | 2 / 5 / 193 | 0 / 138 / 62 |
| Playback of the same actions | 2 / 5 / 193 | 0 / 138 / 62 |
| No unemployment, separation or effort | 0 / 200 / 0 | 0 / 200 / 0 |
| Feedback unrelated to the objective | 200 / 0 / 0 | 164 / 0 / 36 |
| Same optimal actions, reversed in time | 196 / 0 / 4 | 2 / 78 / 120 |
| One-period optimization at each step | 122 / 0 / 78 | 0 / 193 / 7 |

The **order reversal** isolates what the intertemporal restriction adds: the two effort magnitudes are unchanged, but their timing relative to unemployment and its future marginal cost is not. The paired rejection-rate difference versus the benchmark was +97 percentage points (95% descriptive family-bootstrap interval +94.5 to +99). Both diagnostics read the same actions and were calibrated on the same 120 independent two-period optimal cohorts, but the myopic comparator needed a looser tolerance (.05599 vs .02294). This is operational discrimination at separately calibrated tolerances; not an equal realized false-positive-rate comparison, nor superiority over inverse dynamic programming. Consistency of stocks and flows alone cannot distinguish these alternatives: every simulated policy is fed through the same transition.

Among correctly specified cohorts, the interval included the true cost in **188/200**, even though only **2/200** had an empty set; non-rejection and cost coverage are different. Median nonempty width was .146 for the Hamiltonian and .312 for the myopic diagnostic (allowed cost domain width .50). “Informative” means no wider than the chosen .25 convention, not a precisely recovered cost. Intervals and classifications on the replay were byte-for-byte equivalent as values for every paired family. The diagnostic cannot distinguish identical observed policies or identify intentions. The low false-rejection rate is conditional on the designed synthetic measurement process; variation in costs within a cohort, omitted shocks, a wrong horizon or a poor effort proxy could also produce rejection.

**Suggested proposal wording (not a managed revision).** We evaluate whether the timing of labor-market actions is compatible with the marginal conditions of a finite-horizon hiring model. The diagnostic reports the set of common relative costs that rationalize the observations to calibrated tolerance and abstains when the actions carry little information. Forecast accuracy, causal policy effects, employer objectives and real-market identification are not inferred from this test.

**Next discrimination test before real data:** vary the measurement of vacancy effort independently of behavior (different coverage, delay and noise at fixed actions). Keep calibration separate, compare with inverse DP under the same observations, report both false rejection and power, and do not retune on these 200 families. If lack of coverage alone reproduces rejection, do not interpret an empirical rejection as behavioral.

[Prospective design](COMPATIBILITY_DESIGN.md) · [Frozen thresholds](compatibility-results/frozen-calibration.json) · [Blind interval lock](compatibility-results/scoring-lock.json) · [Full scores](compatibility-results/scores.json). From this directory: `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B compatibility.py --output /tmp/new-compatibility-run`; `/usr/bin/python3 -B -m unittest -q`. No historical H2/H3 test set or real data used.
