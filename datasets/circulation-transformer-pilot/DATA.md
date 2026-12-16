# Calendar sample and non-fitted controls

This standalone pilot reads the [frozen international flow release](../international-labour-flows/README.md).
It checks the SHA-256 of `matrices.csv` against the pinned release hash and
[`audit.json`](../international-labour-flows/audit.json) before using any row.
The source notes describe the providers, coverage, and reuse conditions.

## Sample

Each observation is a one-step forecast of a published E/U/I matrix. Rows are
origin states; columns are destination states. The target period is the
destination date. Inputs are the previous four quarters (Eurostat) or twelve
months (ABS Australia, BLS USA, INE Uruguay), oldest first. Every input and
target must be present in the same country/provider/frequency/adjustment/unit/age
series. There is no imputation, frequency conversion, or pooling of raw counts.
Costa Rica's one matrix and Colombia's separate historical averages are not
used: neither provides a contiguous forecasting series.

| Frequency | Train through 2019 | Validation 2020–22 | Test 2023–25 |
|---|---:|---:|---:|
| Quarterly | 896 windows / 32 countries | 184 / 31 | 280 / 27 |
| Monthly | 669 windows / 2 countries | 72 / 2 | 97 / 3 |

Splits are assigned by the **target** date; 2026 is not used. A validation or
test forecast uses the previously observed matrices even when its history
crosses a split boundary. This is one-step evaluation with observed lagged
inputs, not a multi-step rollout from a fixed cutoff. No target matrix, target
margin, or country identifier is passed as a model feature. Countries need
not have a training target: Germany enters the quarterly validation and test
sets, and Uruguay contributes 28 of the 97 monthly test windows. Each split
weights countries equally, then divides each country's weight by its number
of windows. Monthly test windows break down as Australia 36, USA 33, Uruguay 28.

The matrix probabilities condition on the included origin population.
For stock-style evaluation, `prev` and `current` are the destination column
sums of raw counts for the prior and target periods, respectively, each
normalized by its own table total. Thus `prev @ forecast` is a forecasted
linked-sample state share; unemployment is its U share divided by E + U.
The target margin is derived from the same linked-flow table used to score
the matrix. It is not an independent official stock, and the prior table's
destination margin need not match the next table's origin margin. Comparisons
do not harmonize provider ages, linkage, weights, or adjustment. Published
reference periods are not vintage availability dates: this is retrospective
evaluation, not a real-time backtest.

## Controls

`last_100` persists the most recent matrix; `seasonal_100` uses the matrix
from the same season one year ago. For either anchor P, compute its invariant
row distribution π and time reversal with entries
`P_revtime[i,j] = π[j] P[j,i] / π[i]`. The reversible control (`*_0`) is
the average of P and its time reversal, and `*_50` is the average of this
reversible control and the original P. These variants keep the anchor's
invariant weights while retaining zero, half, or all of its stationary net
flow. Invariant weights are properties of the frozen anchor, not measured
population shares. `mean` takes the unweighted arithmetic mean over the
input window. None of these controls is fitted or uses the forecast target.
