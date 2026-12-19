# Did the Hamiltonian penalty earn its place in a shallow duration network?
**No on the primary synthetic screen.** The tuning families selected lambda=0 on the Colombian search clock with the planned 24-origin training budget. The Hamiltonian arm reproduced the no-penalty forecasts exactly. This is a negative result about incremental regularization, not a failure of accounting or evidence against using reachable bounds as a diagnostic.

| Six-month forecasts, in-domain search clock | Median MAE | Coverage of latent target | Mean width | 90% interval score |
|---|---:|---:|---:|---:|
| Rate history only, shallow | 6.84 | 97.2% | 31.83 | 32.54 |
| Rate, stock and duration features (B), no penalty | 1.41 | 99.1% | 9.76 | 10.03 |
| B, generic regularization | 1.49 | 99.1% | 9.62 | 9.90 |
| B, Hamiltonian regularization selected on development | 1.41 | 99.1% | 9.76 | 10.03 |
| B plus demographic composition, no penalty | 1.49 | 99.2% | 10.16 | 10.42 |
| B, linear quantile model | 1.58 | 98.9% | 10.67 | 11.04 |
| Simple survival | 4.01 | 97.3% | 20.95 | 21.56 |

Lower scores are better. Widths, scores and errors are on the scale of people in prolonged search per 100 initially unemployed. Robust training and calibration used reported bands including unknown durations, **not** the midpoint as ground truth. High coverage of the latent target is consistent with conservative calibration on whole observation bands; it is not exact 90% calibration or proof of structural fidelity. At test no primary ensemble median was outside its origin-specific attainable envelope. Against generic shrinkage, H minus generic interval score was +0.133 (95% descriptive paired-family bootstrap interval +0.119 to +0.146); against the no-penalty and placebo arms the difference was zero. Initializations, overlapping origins and twins are not independent replicates.

**What helped.** The shared input bundle of current/lagged stock, duration composition and nonresponse helped relative to the rate-only network, in a design deliberately pairing identical rate histories with different compositions. The contrast does not isolate duration from total stock and reporting information. Age/sex shares did not improve the primary no-penalty comparison in this generator; this is not a test of demographic importance in Colombia or of subgroup fairness. Under the minimum clock a positive H weight was selected, but that secondary result cannot replace a failed primary test.

**Where reliability failed.** When retention shifted in the last part of each path, overall primary coverage across test origins fell from 99.1% to 68.5%, with mean interval score rising to 56.91. The aggregate includes pre-shock origins; it is not coverage only at the break. Repeating training with 12 and 48 origins per training path did not select an active H weight for the primary search-clock B model either. Having many simulated regional paths is not the same as having a long observed Colombian history.

**Decision.** Do not present the new neural-H hypothesis H-DUR2 as supported, launch a confirmatory national neural fit, or escalate to a Transformer/dropout to rescue this test. Carry forward a simple duration-input baseline, the two-clock measurement audit, and the Hamiltonian envelope as a diagnostic for implausible trajectories. Validate the availability of matched previous-worker GEIH duration aggregates before a real Colombian contrast. Synthetic Mexican/Chilean views, confirmatory subgroup coverage and the longer architecture ladder were not run in this Colombia-focused round.

[Design](DESIGN.md) · [Fit lock](results/fit-lock.json) · [All scored arms](results/summary.csv) · [Primary verdict](results/verdict.json). Reproduce with NumPy using `OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B neural.py /tmp/fresh-duration-neural` from this directory. `/usr/bin/python3 -B verify.py results` independently checks stored intervals and scores; `/usr/bin/python3 -B -m unittest -q` checks gradients, causal feature separation, paired rates and quantile order.
