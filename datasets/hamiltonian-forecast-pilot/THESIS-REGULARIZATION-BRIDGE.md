# Can thesis regularization add more than target shrinkage?

**Status:** research decision and proposed experiment; no new fit, accepted
Smith revision, or change to the Colombian duration manuscript.

## What the thesis comparison can identify

[Original thesis notebook, commit `b3bc4d7`, Tables 9.4–9.5](https://github.com/manrriman/Tesis-PHD/blob/b3bc4d7/Verificacion_Objetivos_1_2_3_Tesis.ipynb)
stores forecasts of headline unemployment at three months for nine countries.
The forecasts are fit separately by country. Its Colombia ablation lowers RMSE
from 1.7395 to 1.6580 percentage points, but changes the social weight from 0.40
to 0.35 at the same time as it turns the Hamiltonian weight from 0 to 0.30.
That contrast does not identify the effect of adding the term, even for Colombia.

With the code's fixed reference level of 6.5, the implemented target is
$m=0.61u_t+0.35\operatorname{HP}(u)_{t+h}+0.26$. Its added gradient is
proportional to $\hat y-m$. For each fixed observation and weight $\gamma$,

$$
(\hat y-y)^2+\gamma(\hat y-m)^2
=(1+\gamma)\left(\hat y-\frac{y+\gamma m}{1+\gamma}\right)^2
+\frac{\gamma}{1+\gamma}(y-m)^2.
$$

The last term is constant with respect to the prediction. Retaining the scale
also preserves this part of the output gradient before clipping. This is
**shrinkage toward a constructed target**, not a state/co-state equation or a
test of behavioral optimality. Re-labeling the same term cannot test whether
economic structure adds information. Checking distance to that same target
after training is not independent evidence of faithful explanation.

The notebook builds an effective rate from reported and annual-derived values,
builds the two-sided HP trend on the whole series, and uses adjacent train/test
slices without checking when each training label matured. It does not directly
feed the future trend to the held-out inference loop, but its historical
training/evaluation construction is not suitable for a real-time claim. It also
does not establish country transfer. See [real-time forecast evaluation
pitfalls](https://doi.org/10.1007/s10618-022-00894-5) for the information-set test.

## Do not repeat spent experiments

| Existing result | Decision for the bridge |
| --- | --- |
| [Release-masked synthetic H2](REPORT.md): the projected optimality penalty loses to matched accounting and generic smoothing. | Keep the existing synthetic test sealed; reuse its comparator design and code, not its test observations for tuning. |
| Local released-flow gate (`FLOW_GATE_REPORT.md`): the development rule selects no correction in the tested design. | Do not promote the term by choosing a new subgroup after scoring. |
| Local band-only test (`../duration-adjusted/band-poc/REPORT.md`): the primary clock selects zero penalty; coverage fails under an unseen retention shift. | Test coverage and interval score before reporting narrower intervals as better. The negative result remains in scope. |
| Local threshold decision test (`../duration-adjusted/decision-poc/REPORT.md`): calibrated survival resolves 393/640 stable synthetic cases correctly with one error; the attainable range resolves 177/640 correctly with no error. | A conservative range can support a conditional conclusion, but it is not a generally superior decision rule and the equivalent forward accounting remains a comparator. |
| Local Mexican first-release rate reference (`../labor-panel-pa-balkans/MEXICO_REFERENCE_BASELINE.md`) already compares persistence and seasonal naïve. | Reuse its dated rate benchmark if eligible; it neither observes the missing structural inputs nor proves a regularization gain. |

## Two targets, two decisions

**Keep the current manuscript:** On the same GEIH respondents, how does the
definition of prolonged job search change classification, and under which
retention assumptions does that difference change a six-month scenario
conclusion? The local draft and claim–evidence matrix under
`../duration-adjusted/study-design/`
already support endpoint decompositions, boundary sensitivities and conditional
threshold contacts. These explain how assumptions affect the answer, not what
caused unemployment. Logical measurement bounds, feasible scenario sets,
sampling uncertainty and calibrated predictive intervals are different objects.

**Separate contingent three-month headline rate study:** Is there a material
out-of-sample gain from a structural residual beyond strong smoothing and
accounting controls? If point prediction stays flat, does calibrated uncertainty
or explanation improve on independent targets? Do not change the manuscript
unless the new evidence warrants a different contribution.

| Eligibility today | Appropriate next use |
| --- | --- |
| Colombian GEIH matched 2024 cross-sections | Native two-clock measurement and retrospective conditional illustrations. They do not furnish longitudinal persistence labels or a monthly forecast holdout. |
| Mexico and Chile | Mexico: first-release headline baseline and separate grouped duration evidence. Chile: quarterly duration sensitivity. Do not convert quarters into independent monthly targets. |
| North Macedonia and Serbia | Candidate gross-flow history; audit release timing, breaks and independent effort measurements before a real-time structural arm. |
| Bosnia and Herzegovina, Montenegro, Peru and Albania | Check native definitions and cells before admitting comparable targets; fragmented duration bins, short recorded tails or annual points cannot validate continuous one-year dynamics. |

The old panel's vacancies/separations are numerically redundant with derived
flow proxies, not independent measurements. No country is currently cleared
for an empirical intertemporal optimality test. See the
local eligibility audit (`../labor-panel-pa-balkans/empirical-eligibility-audit-2026-12-10.json`)
and [measurement inventory](../duration-adjusted/REPORT.md).

## Smallest informative next step

1. **No-training admission check.** Build a release/period mask for observed
   target and inputs, include study dates and breaks, and require every training
   label to have been published by its fit cutoff. Reuse the existing Mexican
   reference dates and candidate flow audit first. If only published rates pass,
   test a causal shrinkage control only; if independent released transitions and
   a defensible effort measure do not pass, stop the structural arm.
2. **One matched comparison.** Freeze three months, fresh origins, target
   definition and a material paired-error margin before evaluation. Compare
   persistence and seasonal naïve, a shared model with fixed social weight
   and no extra penalty, the same model with origin-safe generic smoothing,
   and an origin-safe adaptation of the thesis proxy. Its exact pseudo-label
   form is an equivalence check, not a new model. Add accounting-only and a
   single projected stationarity residual from the existing H2 pilot only on
   an admitted structural input set. Give both arms identical available inputs,
   architecture, tuning budget and data splits; include a time-placebo if the
   mask permits it. Estimate differences on paired blocked outcomes, by country
   and stress regime; do not treat overlapping origins as independent.
3. **Separate successes.** For prediction use paired MAE and a material margin
   against the strongest simple and matched generic controls. For uncertainty
   use the same frozen calibration procedure, compare actual coverage and
   weighted interval score before comparing width; see [Bracher et al.](https://doi.org/10.1371/journal.pcbi.1008618).
   For explanation ask which observed transitions or scenario assumptions
   change a threshold conclusion; verify with forward replay and compare to
   the same non-Hamiltonian accounting sensitivity. If explanations only
   reproduce the training proxy, there is no added explanation claim.

If the proxy matches the structural arm, the appropriate interpretation is
ordinary regularization, not a Hamiltonian advantage. If the data are missing
or the gain vanishes at the information-set gate, retain only the current
conditional GEIH contribution; do not tune on the failed gate. A later gain
would justify bounded further testing, not a claim about policy effects or
optimal behavior by firms.
