# v4b.3 — What transfers when the equivalence family changes?

**The frozen detector did not generalize consistently.** It distinguished
ambiguous interaction signs from stable ones under directional perturbations,
but lost to absolute output SHAP on both criteria under perturbations
localized in energy. The admissible family is part of the question, not an
incidental detail of evaluation.

## Frozen comparison

The [preregistered design](PREREG_v4b3.md) was run without amendments.
The [runner](evaluate_v4b3.py) verified the v4b.2 source files, reconstructed
only the six previously admitted students, and exactly reproduced the saved
validation and test RMSEs, active-cell scores, margins, signs and indices
(maximum absolute difference 0). No target training or threshold changes.
All 12 independent systems met the class support requirement for every family.
There were 128 origins per system and three active drivers at 1, 6 and 12
months. Each method withheld the same 576 of 1,152 active cells **in number**,
not necessarily the same cells. Each method's choices were fixed across
families. Unresolved cases use budget but enter neither rate denominator.

Average sensitivity / false-positive rate in percent, weighting systems
equally. Sensitivity counts ambiguous explanations withheld. False positives
are stable explanations withheld. High sensitivity and low FPR are desirable.

| Reference family | Structural | Seed spread | Output magnitude | Source rule on true dynamics |
|---|---:|---:|---:|---:|
| Original, new systems | 81.78 / 2.89 | 75.56 / 50.95 | 81.20 / 28.47 | 95.62 / 0.00 |
| Directional | 89.20 / 9.62 | 79.70 / 53.62 | 85.27 / 38.02 | 97.97 / 15.20 |
| Localized | 48.78 / 60.76 | 59.01 / 70.07 | 62.55 / 55.16 | 53.81 / 62.23 |

The last column is not deployable. Even replacing the learned trajectories
and canonical dynamics with the true ones did not restore performance for
localized perturbations. An explanation based only on poor forecast accuracy
is inadequate. This comparison does not isolate every source of error.

Mean paired gains in percentage points with descriptive 95% percentile
intervals from 10,000 whole-system resamples. Positive favors the structural
score for **both** columns: sensitivity gained and false positives avoided.

| Family / rival | Sensitivity gain | FPR reduction | Both rates better |
|---|---:|---:|---:|
| Directional / spread | +9.50 [6.11, 12.68] | +44.00 [40.05, 47.72] | 12/12 |
| Directional / magnitude | +3.93 [1.02, 6.56] | +28.40 [26.08, 30.77] | 9/12 |
| Localized / spread | −10.23 [−11.11, −9.48] | +9.31 [3.04, 15.69] | 0/12 |
| Localized / magnitude | −13.77 [−15.23, −12.44] | −5.60 [−7.93, −3.28] | 0/12 |

This fails the frozen consistency criterion. On the original family the
gain in sensitivity over magnitude was only +0.58 [−2.98, 4.36] points.
Mean ensemble forecast RMSE was 0.14423 and active output SHAP MAE 0.04278
in synthetic units. Retained stable-sign error for the structural score was
0.64% directional and 0.11% localized, conditional on different selected
sets; neither is an ambiguity detection rate.

## Heterogeneity

Structural sensitivity / FPR in percent. The global decisions within each
system are unchanged; these are not new quotas.

| Stratum | Directional | Localized |
|---|---:|---:|
| Month 1 | 94.2 / 12.4 | 58.3 / 92.6 |
| Month 6 | 88.7 / 9.9 | 45.6 / 64.5 |
| Month 12 | 87.5 / 8.5 | 43.8 / 56.5 |
| Input scale 0.2 | 90.1 / 0.7 | 17.9 / 0.0 |
| Input scale 0.6 | 75.3 / 8.6 | 30.6 / 32.6 |
| Input scale 1.2 | 87.7 / 19.5 | 61.7 / 91.0 |
| Input scale 1.8 | 94.7 / 21.2 | 72.1 / 97.2 |

All entries average 12 systems except directional sensitivity at 0.2 (8)
and localized FPR at 0.6 (11), where some strata lack the relevant class.
The source gate increases with energy, while the localized gate decays
above its peak. The high-excitation false positives are consistent with
this mismatch; excitation is not itself the latent energy.

| System | Forecast RMSE | Output SHAP MAE | Directional sensitivity / FPR (%) | Localized sensitivity / FPR (%) |
|---:|---:|---:|---:|---:|
| 0 | .17642 | .04611 | 97.7 / 20.2 | 51.9 / 52.1 |
| 1 | .16201 | .04972 | 72.4 / 0.4 | 41.8 / 91.7 |
| 2 | .09161 | .03330 | 80.4 / 0.9 | 47.4 / 65.7 |
| 3 | .12011 | .03079 | 97.6 / 13.3 | 50.8 / 47.1 |
| 4 | .11510 | .03256 | 98.3 / 24.3 | 53.6 / 45.5 |
| 5 | .16815 | .04400 | 90.0 / 7.9 | 50.5 / 42.2 |
| 6 | .16840 | .05347 | 90.2 / 1.0 | 41.9 / 79.9 |
| 7 | .10210 | .02571 | 77.1 / 0.0 | 48.8 / 60.3 |
| 8 | .15625 | .03855 | 100.0 / 23.1 | 48.4 / 51.7 |
| 9 | .19000 | .06397 | 80.1 / 4.3 | 48.9 / 72.6 |
| 10 | .17452 | .05525 | 87.5 / 5.9 | 48.6 / 67.6 |
| 11 | .10607 | .03988 | 99.0 / 14.1 | 52.9 / 52.6 |

## Exploratory: the same observation can require different decisions

After inspecting the primary results, we compared the two transfer labels
on exactly the same cells. Of 9,304 cases resolved by both families, 5,078
(54.58% pooled, 54.51% mean across systems) switched class. Directional
ambiguity with localized stability occurred 1,241 times and the reverse
3,837 times. These are changes in **ambiguity labels**, not changes in
forecasts or necessarily reversals of the canonical sign.

For a binary detector that receives no family identifier, any fixed decision
must be wrong under at least one label on each disagreement. With the two
families weighted equally on the common resolved set, the empirical mean
classification error is therefore at least 5,078 / (2 × 9,304) = **27.29%**.
This elementary bound concerns binary decisions under those weights, not
forecast error, selective risk, or a universal population bound.

Reproduce the exploratory counts from the deterministic analytical controls:

~~~python
import evaluate_v4b3 as v
for i in range(12):
    system = v.System(43800+i)
    (_, w, _), (x, order) = v.generate(system, 43900+i)
    margins = v.reference(system, x, w, order)
    active = v.src.active_cells(order)
    a, b = (margins[k][active] for k in ('directional', 'localized'))
    print(((a > .01) & (b < -.01)).sum(), ((a < -.01) & (b > .01)).sum(),
          ((abs(a) > .01) & (abs(b) > .01)).sum())
~~~

## Implication for r07

Specify which alternatives are admissible and why. Report the interaction
range and withhold a signed internal claim if plausible families conflict.
For a new study, test a predeclared union of families on fresh systems,
including one further held-out family. Track the stable explanations lost
to conservative reporting. Keep output SHAP distinct from the internal
sign. This result does not justify a causal interpretation on a real panel.

Full [results](results_v4b3.json) include support, paired gains, system and
stratum rates and hashes. Maximum reference disagreement was below 1.50e−12;
the largest numerical diagnostic was below 2.66e−12. All estimates are
conditional on one frozen ensemble and this distribution of 12 systems.
