# What two releases guarantee before seeing either value

## Problem

A linked table F has known origin masses r, destination masses c and is nonnegative.
At the forecast origin t both margins describe **the preceding transition into t**.
The neural context may use these margins, earlier histories and a statistical
forecast b, but no hidden cells. Conditional on that context, keep b, W fixed.
The full-information score in percentage points is

    f(F) = b + <W, F − r cᵀ>                 (masses normalized to one).

Query two distinct **raw** cells simultaneously at unit cost each. Let Q denote
their indices. Define D(Q) as the largest |f(F)−f(G)| over two nonnegative tables
with those same margins and equal entries on Q. This is the maximum uncertainty
remaining after seeing the answers, taken *over* all possible answers. It varies
with the score and the margins. It is not the error against future unemployment.
All guarantees are conditional on the given margins; in particular rounded counts
are treated as the released table, not the true population.

## Proposition: a six-candidate design rule

On K₃,₃ remove the two queried edges. List each remaining simple cycle once,
choosing either orientation. Write C for its alternating ±1 matrix, g(C)=|<W,C>|,
h(C) for the smallest node mass along C, and h(C,B) for the smallest node mass
shared by C and B (infinity for no common node). Then

    D(Q) = max over ordered distinct cycles C,B
           h(C) g(C) + min{h(B), h(C,B)−h(C)} g(B).

There are exactly three cycles: after deleting adjacent edges there is a K₂,₃
plus a leaf (or its transpose); after disjoint deletions there are two squares
and a hexagon, by relabeling. Thus six candidates per pair, 36 pairs. This is
a constant finite calculation for this table size, **not** a polynomial-time
claim for arbitrary budgeted acquisition.

**Proof.** A table difference X is zero on Q and has zero row and column sums.
Its positive mass at each node cannot exceed that margin. Conversely these
conditions suffice: the positive and negative parts have identical node totals;
add the same nonnegative residual transport to both. The residual exists because
all cells, including queried cells, can receive *common* mass, and both residual
totals agree. This establishes equivalence before observing the answers.

Direct the nonzero entries of X by sign (positive from row to column) and use
absolute values as a circulation. Following positive arcs to a repeat and
subtracting a minimum along the cycle gives a sign-compatible decomposition.
The remaining graph has seven edges and six vertices, is connected, and has
cycle-space dimension two: the five independent balance equations have rank
five by solving on a spanning tree. At most two cycles are needed. Indeed, for
any dependence of three or more active cycle vectors, choose its sign to have
a positive coefficient and subtract a multiple of it from the decomposition
until some positive weight vanishes, without changing X or creating negative
weights. Repeat. Since signs agree, a cycle of weight a consumes a at each
visited node, with shared capacities additive. The best possible gain is at
most the best two-variable packing

    max a g(C)+d g(B),  0≤a≤h(C), 0≤d≤h(B), a+d≤h(C,B).

Conversely, orient each cycle for nonnegative gain. Any such packing gives a
feasible difference, even if signs now conflict: cancellations only *decrease*
positive masses. Fill the higher-gain cycle first then the other up to its
remaining capacity (exchange a unit of lower gain if necessary). Trying both
orders includes an optimum, including one-cycle solutions. This proves equality.
The argument also applies to any connected hidden graph of cycle rank two
with all cells allowed for common mass; a sole simple cycle needs only its
one-cycle term. Structural zeros on the common transport require a new proof.

**Corollary.** After observing Q, let [l,h] be the conditional score range.
Its midpoint minimizes worst absolute deviation from the **same** full score.
Any estimate must be at least (h−l)/2 away from an endpoint in the worst case.
Therefore selecting argmin D and then taking the midpoint achieves the exact
minimax radius min D/2, among nonadaptive two-raw-cell designs with deterministic
reconstruction and worst-case tables. If rates are clipped, the post-query
clipped endpoints remain sharp, but the pre-query radius is only an upper bound.
Do not apply this result unmodified to ratio forecasts, randomized average risk,
uncertain margins, acquisition based on one answer, or a network whose W sees F.

## Why this is a model constraint, not another fit residual

For normalized masses the widths are unchanged by adding row and column constants
to W. Only four interaction contrasts survive; use a 2×2 block with zero final
row and column as the unique representative. D is piecewise linear in W at fixed
margins. Train with the square of half its minimum. Gradients through active
branches exist away from ties; the lower envelope need not be convex. This
penalty can be zero for a *nonconstant* score exactly recoverable from two cells.
It differs from reducing the norm of every response. For example with margins
all 1/3 and observed independent table, any W gives zero correction. A readout
of EE alone costs zero ambiguity after querying EE. The top-left block
[[1,2],[4,8]] with other weights zero has no zero square or hexagon gain
(check the six permutation sums 9,1,6,2,4,8), so every pair has positive cost.
Both fit the same observation. This distinguishes sensitivity to missing
information, not an economic law that favors a particular flow orientation.

**Post-query implementation.** With five independent margins and two observed
entries, a vertex has two additional independent active zeros. Enumerate every
such pair, retaining all feasible vertices, then score extrema. The tests compare
all 36 designs against exhaustive six-unit tables with all 100 strictly positive
margin combinations, including coincident answers and boundary cells. Integer
checks complement the proof; they do not replace it.
