# IA-HLN v5 · what a missing transition can resolve

Exploratory extension of [r13](../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r13.md)
and [v4](../ia-hln-v4/JOINT.md). This is not a replacement for either managed document.
The 2023–25 and 2026 panels have already informed the design. There is no fresh holdout.
The plan below precedes fitting these new arms, not prior inspection of the panels.

## 1. State certificate

Use the same calibrated box of nonnegative tables, visible cells and uncertain
row and population totals as v4. For a table F, let n be the three forward
minus reverse flows around E → U → I → E and let

    k(F) = 100 (max(0,min n) + min(0,max n)) / sum(F).

Write [a,b] for the sharp image bounds computed by the existing seven-subset
solver. Return direction (+ if a > 1e−9, − if b < −1e−9), identified zero
(if a = b = 0), or unresolved otherwise. The zero test is exact at the
returned numeric precision, not a rounding band. An empty feasible set is
an exclusion, not a zero. Positive entries in every cell can coexist with
zero residual circulation. None of these labels implies a causal labour flow.

**Refinement property.** Intersecting the box with another observed equality
gives a subset. If nonempty, its lower bound cannot decrease and its upper
bound cannot increase. Thus every strict direction and every singleton zero
persists. This does not cover replacements of already observed cells, expansion
of margins, new historical inputs or a full table outside the assumed box.
If a correction function has a fixed history and vanishes at zero, identified
zero also implies zero correction. The converse fails for abstention.

## 2. One additional observation

Query only an unresolved feasible table. For missing cell j in row i, let
s be that row's observed sum. For each other row take its feasible mass
interval: [max(observed sum, L), U] if open, otherwise its observed total.
Let A and B sum their lower and upper endpoints. With total limits [T−,T+],
the feasible mass of row i is

    [l,h] = [max(s,L_i,T− − B), min(U_i,T+ − A)].

The possible values of j are [l−s,h−s] if it is the last missing entry
in that row, otherwise [0,h−s]. Necessity follows by summing the other rows;
sufficiency follows because all intermediate sums of intervals are attainable,
and any remaining nonnegative slack fits in an open cell. This is for
continuous counts with no other cell caps or column constraints.

For each candidate use 17 equally weighted midpoints of its feasible interval
(one repeated value for a singleton). Maximize, lexicographically:

1. fraction of hypothetical disclosures resolving either direction or zero;
2. fraction resolving a strict direction;
3. preference for the first row-major cell (order E, U, I).

This is an exact optimum for the finite candidate scores only. The marginal
uniform grid is a decision heuristic, not a calibrated probability model
or a joint prior over tables. Repeat with 9 and 33 points as a sensitivity,
not a search for a winning setting. The selector sees only released entries
and previously calibrated bounds. Do not choose using a completion.

Compare no query, one uniform random hidden cell (exact average over choices),
the proposed policy and hindsight best one cell. The hindsight ceiling is
not deployable. Report both resolved and strict directional rates; compare
on identical initial rosters. Preserve failed intersections. Missing truths
are not scored. Report original templates at their original multiplicities;
masks and seeds do not create independent dates.

## 3. Shape isolation under a shared disclosure policy

Use a controlled two-output subfamily, not the whole ten-output v4 head.
For the same historical features and country embedding, let an identical
network output signed amplitude A = 0.1 tanh(h1) and positive gain
g = 4 + 2 tanh(h2); x = g k. Compare

    Cayley:   A 2x/(1+x²)
    Tanh:     A tanh(2x)
    Softsign: A 2x/(1+|2x|).

All share zero baseline, derivative 2Ag at zero and bound |A|. The first
is the lossless midpoint step with initial state (1,0), off-diagonal
skew magnitude 2gk, zero drive and decay, and readout (0,A). It also has
a direct rational representation with no energy interpretation. Compare
the same coefficients through both evaluators, not as two independent fits.
The controls are ordinary scalar nonlinearities with no imposed storage law.
Identical trainable counts do not make the function classes identical.

Take exact response ranges (endpoints and ±1 stationary arguments for
Cayley, endpoints for the monotone alternatives). A strict cycle sign
alone is not a forecast. Apply v4's joint rule to the signed correction;
if zero or unresolved, use the fixed training-only anchor. For a fixed
history and nonzero A all three shapes have sign(A k) when k is nonzero.
Any common guarantee from this fact and set inclusion cannot, by itself,
establish Hamiltonian necessity. Compare point error and coverage separately.

Fit on 2015–20, select earliest validation U MAE minimum on 2021–22.
Use GRU and attention, seeds 801–803, identical starting weights, 24 full
batch epochs, float64, AdamW and v4 robust loss with the original weights.
Evaluate before and after the same query, freezing the pre-query regression
anchor to isolate the correction. A contradictory disclosure resets the
correction to zero and is counted, not silently removed. No new model for
the query stage. The full table is used for scoring only, never for selection.
Report paired descriptive errors versus the common anchor, no significance
or prospective claims.

### Additional diagnostics

After the first replay, add two cheap, information-matched controls:
first hidden entry in row-major order and uniform choice among hidden
off-diagonals (fall back to all if needed). Also isolate requests with
multiple options. These checks are post hoc. The scored denominator is
all initially feasible rows, not just those later found compatible.

### Post hoc historical comparator

One further check uses the same mask bank on **training windows only**
(2015–20). For each distinct mask, count how often revealing each hidden
entry alone resolved the state correctly among unresolved rows. Use the cell
with the most hits for all subsequent requests under that mask. Ties and
unseen masks use row-major order. This policy learns the easiest cell for a
template, without adapting to the visible counts in the current table.
It is an additional diagnostic after the first grid replay, not a revised
selector. Report correct resolutions per initially eligible row as well as
raw resolutions; a contradictory reveal earns no credit.
