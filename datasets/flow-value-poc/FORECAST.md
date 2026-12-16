# Preserving a national forecast while enforcing the labour identity

**Decision.** Use the immutable-U projection as the accuracy control. A limited correction
is feasible; neither a clipped head nor the quadratic storage term earns credit for
beating a matched simple method by construction. See [design](PLAN.md),
[full metrics](RateResults/scores.csv), [country results](RateResults/countries.csv),
[paired comparisons](RateResults/paired.csv) and [attributions](RateResults/explanations.csv).

## Forecast targets and information

Use the first pilot's [data](../peer-coherence-pilot/DATA.md), [controls](../peer-coherence-pilot/CONTROLS.md)
and [projection](../peer-coherence-pilot/NETWORKS.md). Every forecast origin uses only
completed past quarters. The h=1 / h=4 splits (train, validation, evaluation) are
1,075/118/152 and 982/67/95. Validation uses 17 countries; COL and URY have no eligible
validation rows after the flagged survey breaks. Both participate in training and testing.
Forecasts use revised survey histories, not first-release vintages. No dates from 2026 enter.
The 19-country evaluation and model choice are exploratory, given earlier inspection.

B2 is lag-four P and E regression with seasonal AR errors, not a univariate ARIMA. B3
adds half the historical same-phase increment. At each origin use B2 for h=1 and B3
for h=4. For P and E, rotate the targets and regressors analogously. Neither forecast
uses contemporaneous realized explanatory variables from the forecast horizon.
The statistical controls are unemployment-only; comparisons of the other rates use
only the models with three outputs. The same-quarter-last-year control corresponds to
the jury's seasonal benchmark, not a replication at monthly frequency.

**Anchor.** Let the three forecasts be (p,e,u) in percentage points. For an immutable
unemployment forecast b, set a=1−b/100. Minimizing squared adjustments in P,E subject
to E=aP gives P=clip((p+ae)/(1+a²),0,100), E=aP. This is `protected` when applied to
the statistical triple and `fixed_free` when applied to the free net. `post` is the
nonlinear Euclidean projection of all three free neural outputs, including U, without
an immutable target. `project_anchor` similarly projects the raw statistical triple.

## Where H enters, and where it does not

The additive net learns corrections to the coherent anchor, with separate bias-free
tanh modules for lagged rates, the anchor increment, quarter, country, missingness,
an intercept and each economic series. The first-pilot validation loss and seed pairing
are retained. `free` has three independent bounded outputs; `soft` adds the squared
identity gap; `exact` projects P,E conditionally on its own predicted U inside training.

For the coherent triple define state shares in pp as x=(E,P−E,100−P), with corresponding
anchor z. Add to supervised mean squared rate loss:

    H(x;z) = 0.5 sum_i w_i (x_i−z_i)^2
    w_i = (1 / max(z_i,1)) / mean_j(1 / max(z_j,1)).

This is a local storage geometry inspired by the quadratic Hamiltonian of the flow
model. The anchor is a statistical forecast, **not** a known economic equilibrium.
The metric is mathematically a weighted quadratic shrinkage penalty, not proof of a
pH dynamical system or causal mechanism. A one-pp floor and unit mean weights control
conditioning. Test w=1 (isotropic), rotated w (permuted), and no storage (exact),
holding heads and training budget fixed. Terms w_i(x_i−z_i)²/2 identify which state
deviations the objective penalizes, not observed worker transitions.

**Protection.** `guarded` restricts the trained energy forecast U to b ±0.015 pp
and recomputes P,E consistently; other guarded names use the same rule. By the
reverse triangle inequality the absolute-loss increase against b is at most 0.015 pp
for every outcome. This is a deterministic design property, not evidence of predictive
gain or a result against another comparator. It also does not protect errors in P,E.

## Results by horizon

| Method | U MAE h=1 | U MAE h=4 | Identity violations h=1 |
|---|---:|---:|---:|
| Same quarter last year | 0.5338 | 0.5217 | n/a |
| Regression with SARIMA errors | 0.3244 | 0.6849 | n/a |
| Damped seasonal change | 0.3286 | 0.5203 | n/a |
| Immutable statistical U | 0.3244 | 0.5203 | 0% |
| Free neural correction | 0.3613 | 0.5267 | 99.34% |
| Reconcile free forecasts afterwards | 0.3533 | 0.5261 | 0% |
| Soft identity penalty | 0.3504 | 0.5261 | 97.50% |
| Exact training, no extra penalty | 0.3608 | 0.5267 | 0% |
| Isotropic | 0.3338 | 0.5267 | 0% |
| Rotated metric | 0.3757 | 0.5268 | 0% |
| Storage H, no cap | 0.3311 | 0.5264 | 0% |
| H + cap | 0.3237 | 0.5230 | 0% |
| Isotropic + cap | 0.3241 | 0.5227 | 0% |
| Free + cap and re-close | 0.3231 | 0.5225 | 0% |

A violation exceeds 0.002 pp (rounding scale, not demonstrated economic harm). Error
is MAE in pp, not percent. At h=1 storage H improves over exact by 0.02967 pp, but
only 0.00268 over isotropic (10/19 country wins) and is 0.00669 worse than the anchor.
With the cap, 89.21% of H corrections hit the limit. The guard drives most of the protection,
not the particular metric. A generic capped correction can do as well or better.
The h=1 capped isotropic method also has lower P and E errors than capped H
(0.4783 and 0.4949 versus 0.5090 and 0.5119).

The paired one-sided upper bound of H + cap minus anchor is +0.00044 pp at h=1 and
+0.00362 at h=4. At h=1 it is +0.02614 versus B3, failing the illustrative 0.020 pp
screen despite the lower point estimate. At h=4 it is +0.01959 versus seasonal naive.
The table also gives the 5% relative comparison using adjusted errors, and two-sided
percentile bounds. Average losses across seeds and countries by target date, then resample
the same dates in circular blocks of four (5,000 draws). Eight and five dates are not
enough for a formal panel claim. No confirmatory tests or significance claims.

## Explanations and heterogeneity

The second pilot's [macro](../peer-context-pilot/MACRO.md) and [education inputs](../peer-context-pilot/LABOUR.md)
are lagged by one quarter per token using its exact encoder. Missing values are masked;
no policy-rate proxy. The original masks-only arm lacks the storage penalty. Compare it to exact
training (0.3648 vs 0.3608 pp). The separate [same-H comparison](MatchedResults/scores.csv)
keeps the penalty fixed. At h=1 H with values vs masks alone scores 0.3311 vs 0.3276
before guarding and 0.3237 vs 0.3232 after. At h=4 the corresponding uncapped
scores are 0.5264 vs 0.5233. These are ablations, not feature-selection rules. Only North Macedonia has the verified
vacancy measure at recent origins. At h=1 its country MAE is 0.3389 with the vacancy branch
vs 0.3341 with its availability flag alone. Other countries are not independent validation
of the vacancy series. No Colombian vacancy value is substituted.

For an output correction d=sum g_j, the reported post-guard components are g_j times
clip(d)/d (factor one at d=0 in the interior; clip includes feasible rate bounds).
They sum to the change in U to numerical precision. Values can cancel; a large term
can exceed the net cap. This explains the learned **correction**, not B2/B3, an
economic causal effect or a full labour transition. [Stability](RateResults/stability.csv)
requires nonzero sign agreement in all five seeds: among 529 active country-date-feature
cells for the four external inputs at h=1, H agrees in 410, isotropic in 432 and
unpenalized exact in 420. No evidence that H uniquely stabilizes explanation.
For COL, sign agreement for H is 8/8 CPI, 6/8 FX, 4/8 industry and 7/8 education.

In Colombia h=1 the anchor scores 0.7717 and H + cap 0.7752, versus B3 at 0.6845
and the free correction at 0.8538. At h=4 H + cap scores 1.1754 versus seasonal
naive at 1.0576. A country-specific winner should not be chosen after inspection.

## Why limiting a correction cannot guarantee beating every reference

This extra [post-hoc feasibility check](RateResults/margin.csv) reads **forecasts only**.
For an estimate f and reference b in [0,100], the maximum over outcomes y of
|y−f|−|y−b| equals |f−b|, attained at y=b. For a finite set of references, minimizing
the worst such discrepancy yields its midrange and radius (max b−min b)/2. Therefore
a strict, per-origin, all-outcomes guarantee below δ for every reference exists iff
that radius is below δ. With B2 and B3 and δ=0.020 pp, only 27/152 h=1 and 11/95 h=4
country-dates allow one. Colombia: 0/8 and 0/5. Adding B1 leaves 1/152 and 7/95.
For two references the average radius also lower-bounds the larger of the two mean
absolute deviations from a proposed prediction vector, so this guarantee cannot
simply be recovered by averaging dates. These are *worst-case*, not empirical,
claims; nothing in this calculation prevents beating all benchmarks on actual data.
The jury's non-inferiority target is a paired population-mean test, not this stronger
per-origin guarantee. Protect one independently justified anchor and test the others.
