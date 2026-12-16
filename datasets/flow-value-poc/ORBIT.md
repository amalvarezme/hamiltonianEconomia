# Signed-current sensitivity of unemployment forecasts

This post-hoc falsification asks how much the direction and magnitude of
circulation can change a one-step unemployment forecast **at fixed stationary
marginals and pair traffic**. It does not fit models or estimate a prediction
interval. Exact endpoints here refer to the algebra, not sampling precision.

## Sharp conditional range

For a strictly positive E/U/I transition matrix `P`, let `πP=π`, `D=diag(π)`,
`W=DP` and `S=(W+Wᵀ)/2`. Holding `π` and off-diagonal pair totals
`W_ij+W_ji=2S_ij` also fixes the diagonal, since
`W_ii=π_i−Σ_{j≠i}S_ij`. The skew remainder has zero row sums, which in three
states forces three identical oriented coefficients. Thus all feasible flows
have the form `S+aC`, where `C_EU=C_UI=C_IE=1`, the reverse entries are −1,
and the diagonal is zero. Entrywise nonnegativity is equivalent to
`|a|≤b=min(S_EU,S_UI,S_IE)`: both endpoints are feasible, and moving beyond
one makes an entry negative. The endpoint kernels may have zeros.

For a prior share vector `x`, let `z=xD⁻¹S` and `v=xD⁻¹C`. Then
`u(a)=100(z_U+a v_U)/(z_E+z_U+a(v_E+v_U))` has derivative with sign fixed by
`v_U z_E−z_U v_E`. Participation is positive even at the endpoints: the E
and U rows retain their positive diagonals, and both I exits cannot vanish at
the same endpoint. Evaluate only `a=±b`; their minimum and maximum are attained,
even if the function is constant. The full kernel is at its original `a`,
stationary time reversal is at `−a`, and their rate gap cannot exceed the
width. At `x=π` the width is zero. The midpoint **in current** (`a=0`) is the
discrete-time reversibilization, not necessarily the midpoint of the rate
interval or the frozen zero-current generator ablation in [T1](CURRENT.md).

For a secondary test, allow `x'` to vary by at most .005 in total variation
(0.5 percentage points of share reallocation). In the three-state simplex
`TV(x',x)=max_i|x'_i−x_i|`: in a zero-sum three-vector one sign has at most
one nonzero coordinate, whose magnitude equals the sum of the opposite sign.
Intersect the resulting coordinate box with the simplex. Enumerate vertices
by fixing two coordinates at box endpoints and solving for the third. For
fixed current, a mixture of vertices produces a participation-weighted
average of their rates, so the exact joint extrema occur at a vertex and
one of the two current endpoints. The TV radius is illustrative, not fitted
to the lagged-share or cohort mismatch.

## Held-out falsification

Frozen pilot 3, read with the original fingerprints and targets: 20 Eurostat
countries with 12 quarterly test dates each; AUS (36), URY (28), and USA (33)
monthly dates, shown separately. Colombia is not in this matched quarterly
cohort. Inputs are each model's frozen `P` and the last available observed
destination shares; the target's linked-cohort shares are used only to score
misses. Markov and pH use five seeds and seasonal uses one; all dates have
their full eligible seed set. Every full/reversed forecast was contained and
the largest stationary-control width was 7.11×10⁻¹⁵ pp.

| Quarterly model | Width mean / median (pp) | P vs reversal mean gap (pp) | Outside every seed (of 240) | ≤.02 pp at every seed | Joint TV mean width (pp) / outside every seed |
|---|---:|---:|---:|---:|---:|
| Markov | .543 / .380 | .070 | 116 | 0 | 1.314 / 26 |
| pH | .175 / .145 | .017 | 197 | 22 | .958 / 68 |
| Seasonal | .562 / .376 | .071 | 136 | 11 | 1.334 / 38 |

Monthly mean fixed-`x` widths (Markov / pH / seasonal) were .298 / .029 /
.303 pp in AUS, .330 / .120 / .328 in URY, and .163 / .025 / .170 in USA.
All 33 narrow quarterly model-dates missed the outcome under every seed;
with joint TV uncertainty no model-date in any scope stayed uniformly narrow.
Even the larger intervals miss: they do not cover errors in pair traffic,
stationary marginals, or the actual origin composition. A small width can
justify **not explaining** a forecast with circulation, or replacing a
kernel with its reversible counterpart within the declared rate-change budget.
It cannot justify trusting the forecast or keeping actual error below .02 pp.
Conversely, a wide interval does not show that circulation helped.

[T2](BOUNDS.md) bounds flow statistics over hypothetical tables with observed
origin/destination margins; this audit varies only forecast circulation at
fixed forecast traffic and stationary weights. Neither recovers the sign
from aggregate stocks. [T1](CURRENT.md) measures the actual full/ablation
contrast; this envelope bounds all within-budget current scenarios instead.
The candidate contribution is an auditable diagnostic plus the failure of
predictive-interval and robust screen interpretations on these frozen cohorts,
not a novelty claim for the standard decomposition or evidence of improved
forecasting.

## Replay and artifacts

From the repository root:

    implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/flow-value-poc -p test_orbit.py -v
    implementations/peer-coherence-pilot/.venv/bin/python -B datasets/flow-value-poc/orbit.py --check

Omit `--check` to create `OrbitResults` when absent; existing results are not
overwritten. [Summary](OrbitResults/summary.json) records the input hashes
and scope/model statistics. [Country table](OrbitResults/country.csv) and
[date audit](OrbitResults/dates.csv.gz) give the same units; date value
columns, including interval endpoints, average the eligible seeds for
description only. `outside` and `small` at each date are seed fractions;
`_all` means the event holds for every eligible seed separately. Scope means
average dates within country and then countries equally; medians are across
dates after seed averaging. No seed is an independent observation.
