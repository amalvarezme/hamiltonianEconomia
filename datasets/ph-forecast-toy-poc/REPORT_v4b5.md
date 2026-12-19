# v4b.5 — Coarser explanations after an interaction sign is withheld

**Both pilot targets were met in fresh synthetic systems.** The six frozen
models supported a correct internal-sum sign on 54.75% of previously withheld
cells on average. Among the fallback signs released, 0.63% lacked a material
matching reference. The fallback explains a different quantity: it does not
recover the missing interaction sign or separate interaction and dissipation.

## What the rule explains

The [design](PREREG_v4b5.md) was frozen before calculating fallback outcomes.
The [runner](evaluate_v4b5.py) reproduces the original ensemble and the
v4b.4 fine decisions, using the same eligibility condition in both cohorts.
For every fit, first sum the signed Shapley contributions of interaction
and resistance. Then take the smallest and largest sums across fits.
Report a sign only if the full range is above +0.01 or below −0.01. Taking
the range of each component before adding would allow mutually incompatible
representations to be combined.

The S, D, L and held-out X transformations of v4b.4 preserve the combined
internal field and port map. At a fixed history the summed output change
is the sum of internal and direct changes plus numerical error. Shapley
linearity therefore gives this second route to the internal attribution:

    internal SHAP = output SHAP − direct SHAP − numerical residual
    direct SHAP   = horizon × first-row port coefficient × scenario input

The second line holds for this specific constant port matrix, constant
scenario, zero baseline and linear first-coordinate readout. The reference
also integrates the internal field independently by NumPy midpoint steps
and averages all 24 insertion orders. The two routes and the original games
agreed within 1e−8. The fallback is a reporting rule, not a new forecaster.
Neither forecast nor total output SHAP is suppressed.

## Conditional recovery

One cell is a system, origin, active driver and horizon. Each cohort has 16
systems × 128 origins × 3 active paths × 3 horizons = 18,432 cells. The
original six student fits were reconstructed without score discrepancy.
The replay matched both U and expanded-reference counts at each horizon
for every prior system. Fresh systems used new seeds without adaptation.

| Cohort | Withheld by fine gate | Coarse signs issued | Correct | Opposite | Near-zero reference |
|---|---:|---:|---:|---:|---:|
| v4b.4 replay | 17,166 | 9,418 | 9,319 | 1 | 98 |
| Fresh, primary | 17,341 | 9,554 | 9,494 | 0 | 60 |

Percentages below are unweighted system means. Intervals are descriptive
95% percentiles over 10,000 whole-system resamples; the cells and the six
shared fits are not independent replications.

| Fresh endpoint | Mean [interval] | Frozen target |
|---|---:|---:|
| Coarse signs issued / withheld | 55.09% [54.84, 55.38] | Descriptive |
| Correct coarse signs / withheld | 54.75% [54.25, 55.20] | At least 50% |
| Unsupported / coarse signs issued | 0.63% [0.05, 1.44] | At most 10% |

The replay means were 54.87%, 54.29% and 1.05%, respectively. In the fresh
cohort, mean absolute simulator contribution on released cases was 1.1263
and mean absolute estimation error was 0.2031 in synthetic units. Reliable
signs do not guarantee precise magnitudes. Requiring both internal and
direct signs issued 9,373 paired reports, 9,314 supported and 59 with at
least one near-zero reference; there were no opposite material signs.
The internal rule issued zero signs on the 6,144 null cells in each cohort.

## Rules with the same reporting count

Each method receives the same eligible pool and per-system budget. A proxy
sign is judged against the **internal** sum, not its own target. The random
row is the exact expected rate for a uniform subset of ensemble-mean internal
signs. Positive gain means fewer unsupported reports using consensus.

| Fresh rule | Mean unsupported | Gain over rule, percentage points [interval] |
|---|---:|---:|
| Within-fit sum, then consensus | 0.63% | — |
| Opposite sign of direct forcing, ranked by magnitude | 10.77% | 10.14 [6.58, 13.53] |
| Output SHAP sign, ranked by magnitude | 83.01% | 82.38 [77.24, 87.95] |
| Random withholding of mean internal sign | 23.38% | 22.75 [20.97, 24.51] |

All three lower bounds were positive. The output proxy is a deliberately
different quantity; this is not evidence that SHAP fails to explain the
output. All methods here use Shapley accounting.

**Exploratory, not preregistered.** After seeing the pilot, we also ranked
the same cells by the absolute *mean internal* attribution and kept the same
budget. This stronger comparator had 8,863 correct, 671 opposite and 20
near-zero cases versus 9,494, 0 and 60. Its mean unsupported share was
7.24%; consensus improved it by 6.61 points [5.18, 7.81], favorable in all
16 systems. The two rules shared 8,021 releases. This comparison needs new
confirmation. The check below derives the internal terms from output minus
direct forcing independently of the original signed-channel summation.

## Where fallback remains sparse

Pooled fresh counts; each partition sums to the same 17,341 eligible cases.

| Subset | Eligible | Issued | Correct | Unsupported | Correct / eligible |
|---|---:|---:|---:|---:|---:|
| Month 1 | 6,144 | 2,208 | 2,150 | 58 | 34.99% |
| Month 6 | 5,796 | 3,774 | 3,772 | 2 | 65.08% |
| Month 12 | 5,401 | 3,572 | 3,572 | 0 | 66.14% |
| Physical port 1 | 5,601 | 5,110 | 5,109 | 1 | 91.22% |
| Physical port 2 | 5,803 | 181 | 180 | 1 | 3.10% |
| Physical port 3 | 5,937 | 4,263 | 4,205 | 58 | 70.83% |

The mean masks severe imbalance across ports. These are synthetic input
positions, not named macroeconomic variables. A low reporting rate is not
evidence of low importance.

## End-to-end resolution

| Cohort | Original fine reports | Added coarse reports | Any internal sign | Supported (U) | Supported (U plus X) |
|---|---:|---:|---:|---:|---:|
| Replay | 1,266 | 9,418 | 10,684 (57.96%) | 10,322 | 10,227 |
| Fresh | 1,091 | 9,554 | 10,645 (57.75%) | 10,343 | 10,250 |

On fresh systems the fine-only rate was 5.92%. The policy left 7,787
cells without an internal sign. The hierarchy preserved the 1,091 original
fine claims, including 242 unsupported under U and 335 under U plus X.
Under the expanded reference, 10,250 of 10,645 reports were supported
(96.29% pooled), not 99.37%. The latter number would apply only to the
new fallback level averaged by system. No statement is made about the
identifiability of individual economic mechanisms in real data.

Before a panel study, test whether port 2's loss of coverage is explained by
the direct readout projection, disagreement over latent state, or a broad
spread of input gains. A new challenge should vary port maps and readout,
not only energy and internal factorizations. Keep a separate confirmation
set for the magnitude comparator. This pilot did not change r07.

## Reproducing the exploratory check

From the toy directory, using the same CPU environment as the
[stored pilot](results_v4b5.json):

~~~python
import json
import time
import numpy as np
import torch
import evaluate_v4b5 as v

torch.set_num_threads(1)
record = json.load(open('results_v4b5.json'))
models, _ = v.prev.reconstruct(time.monotonic())
deltas, matched, counts = [], [], []
for i, row in enumerate(record['fresh']['systems']):
    teacher = v.prev.System(45800+i)
    (history, w, _), (x0, order) = v.prev.generate(teacher, 45900+i)
    active = v.src.active_cells(order)
    gate = v.fine.envelopes(models, history, w, order)['U'][active]
    keep = v.fine.signs(gate) == 0

    def from_output(model, inputs):
        game, _ = v.src.game(model, inputs, w, order)
        return (game[..., 0]-v.direct_formula(np.asarray(model.ports), w, order))[active][keep]

    actual = from_output(teacher, x0)
    fits = np.stack([from_output(net, history) for net in models])
    pred = np.mean(fits, axis=0)
    signs = v.consensus(fits)
    k = int(np.count_nonzero(signs))
    prev = row['methods']['internal']
    assert k == prev['released'] and int(np.sum(actual*signs > .01)) == prev['correct']
    sel = np.argsort(-abs(pred), kind='stable')[:k]
    ok = int(np.sum(actual[sel]*np.sign(pred[sel]) > .01))
    hit = int(np.sum(np.abs(actual[sel]) <= .01))
    matched.append([k, ok, hit, k-ok-hit])
    deltas.append((prev['correct']-ok)/k)
    counts.append([int((signs[sel] != 0).sum()), k])
print(np.sum(matched,0), np.sum(counts,0), v.interval(deltas), v.interval([1-a[1]/a[0] for a in matched]))
print('wins ties losses', int(np.sum(np.array(deltas)>0)), deltas.count(0), int(np.sum(np.array(deltas)<0)))
~~~
