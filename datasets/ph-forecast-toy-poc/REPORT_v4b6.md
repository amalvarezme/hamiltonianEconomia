# v4b.6 — Robust aggregate signs, but a blind spot at port 2

**The main arm met both pilot targets.** The internal-sum rule recovered
50.91% of eligible signs correctly. Its mean unsupported share was 1.16%.
Yet it released nothing for port 2, and the fine interaction rule released
nothing for **any** port. This is evidence for selective coarse reporting
under these synthetic conditions, not a successful fine decomposition.

The [design](PREREG_v4b6.md) was frozen before fitting. The [runner](evaluate_v4b6.py)
trained six output-only neural forecasters in each of three paired arms.
All 18 fits were retained as specified. The first fit took 3.9 s including
setup, training ended at 64.1 s and scoring the last target finished at
98.9 s on one local CPU thread. There was no real panel or target fitting.

## What changed

Both the synthetic plant and the fitted models have a nonlinear readout
and state-dependent input gains. Students learn from the six-step scalar
history and inputs, not from latent states. Each port has a learned base
direction with a bounded positive scalar gain. This is not an arbitrary
state-dependent rotation of the port map. The energy remains quadratic.
The three arms share draws, initialization IDs and mini-batches, not fitted
weights. A coordinate swap keeps the physical experiment identical but
requires retraining. Rotation changes the plant and its training data.

With nonlinear readout the direct contribution is not generally the
horizon times one port coefficient. Use the discrete decoder gradient
at each substep, then sum and attribute each channel over all coalitions.
The independent simulator uses an analytical readout gradient, explicit
family corners and all 24 insertion orders. The fitted calculation uses
automatic differentiation, signed slope sums and subset Shapley weights.
The two implementations agreed on the true plant to within 1e−8 on all
systems. Each fit passed state, energy, projected residual, decoder,
closure and efficiency checks. Zero of 4,608 null cells per arm received
an aggregate sign.

## Primary result

All 12 targets contributed. Descriptive intervals resample entire systems
10,000 times, conditional on the source fits. No cell-level inference.

| Main-arm endpoint | System mean [95% interval] | Frozen criterion |
|---|---:|---|
| Issued / eligible | 51.51% [51.24, 51.80] | Descriptive |
| Correct / eligible | 50.91% [50.60, 51.17] | At least 50% |
| Unsupported / issued | 1.16% [0.54, 1.83] | At most 10% |
| Forecast RMSE | 0.15256 [0.13542, 0.17050] | Descriptive |
| Active output SHAP MAE | 0.04965 [0.04334, 0.05572] | Descriptive |
| Internal MAE on issued cases | 0.39131 [0.30804, 0.48158] | Descriptive |

Of 13,824 active cells, all were eligible because the learned fine gate
abstained even though 1,120 true U intervals were materially stable. The
main arm issued 7,121 aggregate signs: 7,038 correct, 24 opposite and 59
unsupported because the reference was near zero. Requiring a direct sign
as well produced the same counts. The 1.16% is an average of system
fractions; the pooled fraction is 83/7,121. A correct sign does not imply
a precise magnitude. This pilot and v4b.5 differ in architecture, data and
admission rules, so their difference is not a controlled ablation.

### Equal count, same synthetic target

The target for every rule is the signed **internal sum**, not the output.
Positive paired gain means fewer unsupported releases using consensus.

| Main rule | Unsupported | Gain over comparator, percentage points [95% interval] |
|---|---:|---:|
| Six-fit signed consensus | 1.16% | — |
| Magnitude of mean internal sum | 7.57% | 6.41 [4.51, 8.17] |
| Negative direct contribution | 12.86% | 11.70 [8.61, 14.53] |
| Output sign ranked by absolute output SHAP | 80.33% | 79.17 [74.37, 84.79] |

The magnitude comparison, exploratory in v4b.5, passed its prospective
criterion here. At the same budget it had 6,581 correct, 512 opposite and
28 near-zero cases. The output proxy estimates a different quantity; this
table is not a claim that SHAP is inferior for explaining the forecast.

### Main-arm pooled counts

| Subset | Eligible | Issued | Correct | Opposite | Near zero | Correct / eligible |
|---|---:|---:|---:|---:|---:|---:|
| Month 1 | 4,608 | 1,036 | 962 | 24 | 50 | 20.88% |
| Month 6 | 4,608 | 3,028 | 3,020 | 0 | 8 | 65.54% |
| Month 12 | 4,608 | 3,057 | 3,056 | 0 | 1 | 66.32% |
| Port 1 | 4,608 | 3,940 | 3,940 | 0 | 0 | 85.50% |
| Port 2 | 4,608 | 0 | 0 | 0 | 0 | 0.00% |
| Port 3 | 4,608 | 3,181 | 3,098 | 24 | 59 | 67.23% |

Every wrong material sign occurred at one month on port 3. The absence
of wrong signs on port 2 is not a success: its conditional error is undefined.

## Port 2 diagnosis

| Paired arm | Main | Swap input slots 1 and 2 | Rotate physical port 2 |
|---|---:|---:|---:|
| Target alignment at zero | 0.156 | 0.156 | 0.982 |
| Mean absolute direct contribution, port 2 | 0.221 | 0.221 | 1.397 |
| Material internal references, port 2 | 3,814 | 3,814 | 4,323 |
| Opposing fitted signs, port 2 | 3,811 | 3,826 | 0 |
| Dead zone without conflict, port 2 | 797 | 782 | 444 |
| Port 2 signs issued | 0 | 0 | 4,164 |
| Port 2 signs supported | 0 | 0 | 4,158 |
| Correct recovery, port 2 | 0% | 0% | 90.23% |
| All-port correct recovery | 50.91% | 52.99% | 82.03% |
| All-port unsupported share | 1.16% | 2.36% | 0.78% |
| Forecast RMSE | 0.15256 | 0.15251 | 0.16078 |

The common-eligibility contrast includes all 4,608 port 2 cells in each
comparison. Swap minus main is 0 points [0, 0]; rotation minus main is
+90.23 points [89.65, 90.76]. The unconditioned contrasts are identical.
A simple slot change did not rescue port 2. In main, 82.77% of its reference
sums were material, so silence is not evidence of irrelevance. Rotation
preserves the column norm at a given state but changes its alignment with
the decoder, trajectories, and learned solutions. It does not separately
identify a causal effect of alignment. Alignment at zero is a diagnostic,
not a global measure of observability. The gain did not coincide with
better average forecasting.

## Exploratory replay — is one fit responsible?

Reconstructed the six main fits, checked validation errors and verified
the totals via output minus direct SHAP. Omitting any one fit still
yielded **zero** port 2 aggregate signs. Omitting seed 25 allowed 31 fine
reports overall; every other leave-one-out set still gave zero fine reports.

An additional, post hoc sensitivity check applied the older validation
rule (1.5 times best validation RMSE plus 0.01), retaining seeds 22–24.
That subset issued 3,597 aggregate signs among 4,276 remaining eligible
port 2 cells: 2,974 correct, 431 opposite and 192 near zero. More releases
came with 17.32% unsupported. This is **not** the primary rule and cannot
justify changing the gate after seeing the outcomes.

The next question is whether a prospectively calibrated agreement rule
recovers weakly projected inputs at tolerable risk in new training sets.
Compare per-port coverage as well as error, keep a null and measure
forecast quality separately. The [record](results_v4b6.json) stores counts,
intervals, validation scores, numerical dependencies and configuration
hashes. To reproduce the exploratory check from the toy directory:

~~~python
import numpy as np
import json
import torch
import evaluate_v4b6 as v

torch.set_num_threads(1)
record = json.load(open('results_v4b6.json'))
source = v.Plant('main')
train = v.generate(source, 46701, 2048)[0]
val = v.generate(source, 46702, 64)[0]
models = []
for i in range(6):
    model, error = v.fit('main', 20+i, train, val)
    v.fine.check(error, record['validation_rmse']['main'][i])
    models.append(model)
sets = {'all': np.arange(6)}
for i in range(6):
    sets[f'omit {20+i}'] = np.delete(np.arange(6), i)
rmse = np.array(record['validation_rmse']['main'])
sets['prior gate'] = np.flatnonzero(rmse <= 1.5*rmse.min()+.01)
print(sets)
totals = {key: np.zeros(7, int) for key in sets}
for i, row in enumerate(record['systems']):
    plant = v.Plant('main', 46800+i)
    (hist, w, y), x0, order = v.generate(plant, 46900+i, 128)
    active = v.src.active_cells(order)
    p2 = np.broadcast_to(order[..., None], active.shape)[active] == 1
    games = [v.game(net, hist, w, order) for net in models]
    # Use the alternative output-minus-forcing identity.
    estimates = np.stack([(p[..., 0]-p[..., 3])[active] for p, _, _ in games])
    oracle, bounds = v.reference(plant, x0, w, order)
    truth = (oracle[..., 0]-oracle[..., 3])[active]
    for key, subset in sets.items():
        fine = v.fine.signs(v.fine.hull([games[k][1][active] for k in subset]))
        sign = v.old.consensus(estimates[subset]) * (fine == 0)
        good = sign*truth > .01
        counts = np.array([(fine != 0).sum(), (sign != 0).sum(), good.sum(),
                           (p2 & (fine == 0)).sum(), (p2 & (sign != 0)).sum(),
                           (p2 & good).sum(), (p2 & (sign*truth < -.01)).sum()])
        if key == 'all':
            z = row['main']['methods']['internal']
            assert list(counts[:3]) == [0, z['released'], z['correct']]
        totals[key] += counts
for k, a in totals.items():
    print(k, a.tolist())

~~~
