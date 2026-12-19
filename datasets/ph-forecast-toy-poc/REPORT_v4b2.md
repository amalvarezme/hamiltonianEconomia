# v4b.2 — Can a neural forecaster detect ambiguous mechanism signs?

**Yes, within this simulator and the specified perturbation family.** At 50%
reporting coverage the structural score flagged 434 of 517 ambiguous cases
and none of 335 sign-stable cases. It beat both comparison scores on the
two frozen criteria. It missed 83 ambiguous cases. Agreement among trained
networks alone was less informative. This is not a demonstration of unique
identification, a reduction in sign error, or validation on unemployment.

## Design and checks

The [design](PREREG_v4b2.md) was frozen before simulation and fitting and
needed no amendments. The [runner](evaluate_v4b2.py) trains on independent
sequences from a nonlinear damped system. A neural encoder estimates the
hidden coordinate from six scalar observations and their inputs. The network
learns the rotation rate, state-dependent diagonal resistance and ports.
Training uses only scalar forecast errors for months 1–6. There are no
state or rate targets. Unlike a fully unknown system, the quadratic energy,
observation map, number of states and an announced future input scenario
are known. The test includes month 12, outside the training loss.

All eight fits completed. Six passed the validation rule (11, 12, 13, 15,
16, 17; RMSE limit 0.040046). The last fit finished after 19.4 cumulative
seconds on local CPU, before final scoring. The ensemble test RMSE was
0.022892 in synthetic units. Active output SHAP MAE was 0.007394; mean
absolute null attribution was 0.000586. These are not comparable to v4b
errors because the simulator and supervision changed.

The oracle and fitted games passed the 1e−8 numerical checks. Maximum
recorded error was below 1.40e−12. An independent check recomputed the two
endpoint interactions with NumPy midpoint recurrences and all 24 insertion
orders. Its maximum discrepancy from the stored oracle margin was below
7.0e−13. Source hashes, admitted seeds and the primary confusion counts
were also checked against the [saved results](results_v4b2.json).

## Primary comparison

The 128 held-out origins each contribute three active drivers and three
horizons. The 1,152 cells are dependent, not independent experiments.
Reference signs refer to interaction SHAP only. For the entire prescribed
continuous family, endpoint signs classify 517 cells as ambiguous, 335 as
stable, and 300 as unresolved at the materiality threshold. Null paths are
excluded. The reference labels are not used to rank cells.

Every method withholds exactly 576 internal explanations. A flagged stable
cell is a false positive. Unresolved cells use budget but are in neither
rate denominator.

| Score | Ambiguous flagged / 517 | Stable flagged / 335 | Unresolved flagged / 300 |
|---|---:|---:|---:|
| Structural perturbation | 434 (83.95%) | 0 (0.00%) | 142 |
| Spread across seeds | 392 (75.82%) | 173 (51.64%) | 11 |
| Absolute output SHAP | 412 (79.69%) | 103 (30.75%) | 61 |

At the same coverage, perturbations flagged 42 more ambiguous cases than
seed spread and 22 more than output magnitude. The rate of wrong signs
among retained stable cases was zero for every method, **also without
screening**. The benefit here is discrimination of ambiguity, not improved
sign accuracy. The structural score uses the same admissible transformations
that define the oracle. It tests transfer from the true to the estimated
dynamics under that assumption, not robustness to an unknown family.

## Limits of the advantage

Sensitivity / false-positive rate at secondary withholding budgets:

| Withheld | Structural | Seed spread | Output magnitude |
|---|---:|---:|---:|
| 25% | 55.71% / 0.00% | 51.45% / 5.67% | 50.48% / 3.88% |
| 75% | 91.68% / 28.96% | 93.04% / 92.24% | 95.16% / 71.94% |

At 75% withheld the structural score no longer has the highest sensitivity.
The separate direct rule (margin above 0.01) withheld 377 cells and detected
72.73% of ambiguous cases with no stable cells flagged. Its budget differs.

**Exploratory horizon check.** Re-ranking independently within each horizon,
rather than pooling as specified for the primary analysis, gives the following
counts at 50% withheld per horizon. Each score column is true / false positives.

| Month | Ambiguous | Stable | Unresolved | Structural | Seed spread | Magnitude |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 103 | 34 | 247 | 96 / 0 | 85 / 31 | 79 / 27 |
| 6 | 203 | 144 | 37 | 173 / 0 | 165 / 21 | 162 / 24 |
| 12 | 211 | 157 | 16 | 174 / 7 | 171 / 20 | 168 / 23 |

Zero pooled false positives is not a general guarantee. A separate 12-month
quota rejected seven stable cases. Most unresolved cells are at one month.
Reproduce the horizon check by filtering the last coordinate of
`cells.indices` to 0, 1 or 2 and applying `top` at 0.5 to each saved score.

## Next decision

Before a panel study, test on independently generated systems where the
reference equivalence family differs from the fitted screen. Hold the
detector fixed. Report performance by system, excitation and horizon, with
uncertainty across independent systems. Do not treat stable signs within
one perturbation family as causal economic mechanisms.
