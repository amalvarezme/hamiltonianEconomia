# Dynamic duration bounds under selective nonresponse
**Synthetic result: the prespecified joint screen passed for the two Colombian clocks and the Mexico/Chile measurement templates.** This experiment compares future long-duration stocks after two quarters, not the current static difference between clocks. None of the reported performance measures come from a national GEIH evaluation.

Trained no neural network and estimated no national transition rate. Calibrated on 160 fresh simulated families and tested on 320 different families. Both incomplete masks hide the same count and types of records per family/view; the selective sampler favors the people whose search was already long despite relatively recent job loss. The underlying trajectories never change. The primary condition calibrates on uniform nonresponse, then evaluates selective nonresponse *without recalibrating*. The 90% interval score rewards narrower bounds but also penalizes misses by 20 times the distance outside the bound.

| Synthetic measurement view | Reach coverage | Mean width | Reach score | Survival score | Accounting score |
|---|---:|---:|---:|---:|---:|
| Colombia: search weeks | 90.3% | 11.06 | 12.54 | 16.52 | 17.16 |
| Colombia: shorter of search and time since last work | 96.9% | 9.21 | 9.41 | 14.59 | 11.99 |
| Mexico: grouped durations | 91.6% | 10.93 | 12.10 | 14.48 | 13.24 |
| Chile: known/imprecise search dates | 91.2% | 10.50 | 12.16 | 19.73 | 16.85 |

Widths and scores are on the scale of long-duration people per 100 initially unemployed. For the Colombian search clock the paired mean score difference (reach minus comparator) was −3.98 against midpoint survival (95% bootstrap interval −5.08 to −2.90) and −4.62 against accounting (−5.33 to −3.95). All four views met the declared floors for coverage and paired score contrasts. The four views are measurements on the same synthetic families, **not independent empirical replications**.

**Limit.** Dynamics were deliberately left inside the allowed retention and entrant ranges to isolate response selection. Those assumptions supply real information in this toy; the result does not show that a Hamiltonian is superior to equivalent flow optimization, that the intervals remain valid with misspecified dynamics, or that the Colombian population has these selection patterns. The primary coverage test is a lower floor; 96.9% is above nominal 90% and not evidence of exact calibration. In particular this narrower experiment does not reverse the earlier negative all-view findings in Peru, Bosnia and Herzegovina, or Montenegro. The empirical step still needs an authorized GEIH aggregate and independently supported bounds on dynamics.

[Prospective design](DESIGN.md) · [Calibration lock](results/calibration-lock.json) · [Paired contrasts and verdicts](results/verdict.json) · [All four calibration/test conditions](results/summary.csv). Run locally from this directory with Python 3.12+: `python3 -B shift.py /tmp/new-selection-screen` (fresh directory) and `python3 -B -m unittest -q`. National aggregate inputs only supply reporting templates; source files and previous tests are unchanged.
