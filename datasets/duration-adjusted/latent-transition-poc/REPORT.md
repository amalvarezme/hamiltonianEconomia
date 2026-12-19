# Learned transitions improve stable synthetic bands, not shock coverage

**Decision:** keep the simple pooled transition estimator as the stable-regime
reference. Do not adopt the extra latent representation, claim a unique
Hamiltonian forecasting gain, or start fitting these dynamics on the Colombian
cross sections. The structured approach helped once it received learned rates,
but failed at a regime break that was absent from all inputs at the origin.

Target: long search at six months per 100 unemployed at the origin. All arms
share the same shallow median (stable latent-truth MAE 2.64). Results average
100 independent held-out twin families, 48 overlapping stable origins and
three model seeds. Calibration uses separately held-out families and partially
observed outcome ranges. The table scores against the latent count.

| Stable calibrated band | Coverage | Width per 100 ↓ | 90% interval score ↓ |
|---|---:|---:|---:|
| Fixed rates, statistical | 98.40% | 14.47 | 14.97 |
| Fixed rates, Hamiltonian box | 98.82% | 18.91 | 19.09 |
| Fixed rates, Hamiltonian joint scenarios | 99.37% | 19.74 | 19.85 |
| Pooled learned rates, statistical | 98.49% | 14.58 | 15.06 |
| **Pooled learned rates, Hamiltonian joint scenarios** | **97.39%** | **12.92** | **13.44** |
| Pooled + latent, statistical | 98.53% | 14.62 | 15.08 |
| Pooled + latent, Hamiltonian joint scenarios | 98.74% | 14.15 | 14.37 |

The pooled structural band was **1.66 narrower** than the statistical band
with the same data and rates (paired family bootstrap 95% interval: 1.32–2.01
narrower) and its interval score was **1.61 lower** (1.30–1.95), with 1.10
percentage points less coverage. It also beat fixed joint propagation by
6.82 in width. Fixed joint residual paths alone did not improve on the fixed
box; this particular comparison changed both the dependence specification and
the margin rule and does not isolate correlation.

The pooled estimator reduced true older-stratum retention MAE from **1.25**
to **0.87 percentage points**, and total MAE across the two carry-in entry
rates from **0.341** to **0.223** per 100. The latent features slightly improved
transition MAE again (retention 0.83 pp, entries 0.222), but made the stable
structural band **1.23 wider** and worsened the interval score by **0.93**
relative to the simpler pooled model. A better transition MAE does not
guarantee better predictive intervals. Calibration at a nominal 90% level
against whole outcome ranges produced conservative latent coverage in the
stable test. Relative comparisons are meaningful in this toy; these are not
90%-coverage guarantees for Colombia.

## Stress and attribution

At the origin-48 shock, pooled and latent structural bands both covered
**0%**, despite the pooled structural band meeting the stable gate. Over
12 shifted origins the pooled and latent structural bands covered **28.63%**
and **43.79%**, respectively. The wider fixed joint band covered **74.08%**
over the same shifted window; none passed the 85% stress gate. Stable and
shifted paths yielded byte-identical origin-48 inputs and forecasts, while
their future transition laws differed. The stress result therefore cannot
be fixed by a more expressive encoder using only those inputs.

The backward Hamiltonian and forward cohort propagation agreed to
**5.69e-14** people per 100 on the model's conditional scenario endpoints.
The gain is attributable to learned transitions **and their structured
propagation**, not uniquely to the Hamiltonian. Conditional expected-stock
scenario bounds, computed over the finite residual library, have no
probabilistic coverage interpretation. The separate predictive bands were
calibrated and stress-tested. Both estimates and scenario residuals are
trained only with historical noisy transitions, never oracle parameters.

## Implication for Colombia

This supports a bounded synthetic claim about using learned transition rates,
not a national forecasting claim. The GEIH cross sections already audited
remain appropriate for describing search durations. Before fitting these
rates in Colombia, look for independently validated retention and entry
measurements available at the forecast origin and timely signals for a
regime change. Without those inputs, use Hamiltonian propagation to report
conditional scenarios and sensitivity, not as evidence of operational
forecast reliability. No additional monthly files were needed for this test.

## Reproduction

See [frozen design](DESIGN.md), [raw/calibrated metrics](results/summary.csv),
[paired comparisons, parameter recovery, gates](results/verdict.json),
[fit lock](results/fit-lock.json), and [prediction lock](results/prediction-lock.json).
Run from this folder with the repository's existing NumPy dependency:

```sh
OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B latent.py --output /tmp/new-latent-transition-poc
/usr/bin/python3 -B -m unittest -v
```

The output directory must not already exist. Raw synthetic forecast, rate and
truth arrays are local reproducible files and are ignored by Git.
