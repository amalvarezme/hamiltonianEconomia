# Transition information has headroom; observable Hamiltonian bands fail the gate

**Decision: do not start a Colombian forecasting fit or request more GEIH
monthly snapshots for this hypothesis.** In this toy model, exact transition
means helped, but the range available before the forecast origin did not.
The non-H recurrence returned the same reachable endpoints, so the toy does
not show information or accuracy a Hamiltonian alone can deliver.

The target is long search six months ahead per 100 people unemployed at
the origin, not the unemployment rate. All columns below share the same
shallow median. Numbers are averages across 200 held-out synthetic regions
(100 independent twin families), 48 overlapping stable origins and three
fixed model seeds. Calibration used 50 separate families and the whole
released outcome range; empirical coverage below is against the latent count.

| Stable, calibrated | Coverage | Width per 100 | 90% interval score ↓ |
|---|---:|---:|---:|
| Plain, stock features only | 98.96% | 16.02 | 16.28 |
| Matched, same observable transitions without H | 98.80% | 14.32 | 14.60 |
| H, pre-origin estimates | 99.38% | 19.69 | 19.83 |
| H, oracle transition means | 99.91% | 13.57 | 13.59 |

The observable H band was **5.37 wider** than the matched non-H band
(paired family bootstrap 95% interval: 4.86 to 5.92) and its interval
score was **5.23 worse** (4.76 to 5.73). Adding the available signals to the
ordinary band helped relative to the stock-only band. With ideal information,
width improved by **0.75** versus the matched control (95% interval:
0.64 to 0.85 narrower) and interval score improved by **1.01** (0.91 to 1.12).
The highest coverage is not inherently a win: calibrating against whole
partially observed releases was conservative for latent outcomes in this run.
The stable median MAE was 2.44 in every arm by design.

At the onset of the simulated retention and entry shift, observable H
covered **2.50%**; over the 12 shifted origins it covered **74.38%**, with a
better interval score than the matched statistical control but below the
85% absolute gate. The oracle covered 100% in both slices because it was
given the changed conditional means in advance and widened its bands. It did
not receive the realized outcomes, but its foreknowledge is not operational.

## Implication for Colombia

The Hamiltonian remains useful as a way to state and audit conditional
scenarios: which future long-search stocks are consistent with assumed
retention and entry, and how much tighter transition information would
change those ranges. In this linear setting, simple forward cohort accounting
agreed with its backward endpoints to **4.27e-14** people per 100. Neither
unique forecasting novelty nor a computational advantage was established.
The previous fixed-center width-regularization null still applies; this
experiment tested an interval construction, not another loss penalty.

A prospective empirical test first needs an *independent, dated and
methodologically compatible* source of follow-up or linked transitions:
the fraction still unemployed a month later, and entrants by carried-in
search duration. Check whether the source is usable at each historical
forecast origin. The four audited GEIH cross sections support comparing
the two clocks, not identifying which people stayed unemployed or their
entry ages. Without such a source, keep the Colombia finding descriptive
and reposition H as a scenario/sensitivity tool rather than a narrower-band
forecast method. This synthetic result is not a national transition estimate.

## Reproduction

See [design](DESIGN.md), [calibrated and raw metrics](results/summary.csv),
[paired comparisons and cohort check](results/verdict.json),
[fit lock](results/fit-lock.json) and [prediction lock](results/prediction-lock.json).
Within this folder, using the repository's existing NumPy dependency:

```sh
OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B gate.py --output /tmp/fresh-transition-gate
/usr/bin/python3 -B -m unittest -v
```

The output directory must not already exist. Raw synthetic arrays are
regenerated locally; hashes are in the prediction lock. The first integration
pass inadvertently omitted explicit auxiliary point estimates (but not their
ranges) in the matched control; a failing feature-parity test pinned and
corrected that omission. The final run reused the frozen design and seed
schedule without retuning; the qualitative gates did not change.
