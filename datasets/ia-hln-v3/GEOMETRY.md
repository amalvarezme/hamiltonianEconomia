# Support under partial release

`intervals.support` bounds the linear score of a 3×3 EUI transition table
using only visible cells, absolute row-total intervals and an absolute
table-total interval. NaN means hidden, not zero; an observed zero remains
fixed. There are no column margins or other constraints in this solver.

Let `v_i` be the sum of visible cells in row `i`. With at least one
hidden cell, nonnegativity restricts feasible row totals to
`[max(L_i, v_i), U_i]`. Otherwise the row is fixed at `v_i`, which must
belong to its interval. Every value in any nonempty row interval is attainable:
assign its residual mass to any single hidden cell. Thus the global set is
nonempty exactly when all row intervals are nonempty and the sum of their
intervals intersects the released table-total interval.

At a fixed row total, its extremal score is the visible score plus the
residual mass times the extremal weight among hidden cells in that row.
To maximize, first allocate all mandatory residuals. Over the remaining
row capacities, transfer mass from smaller to larger coefficients whenever
possible; at a fixed total this exchange cannot decrease the score. Hence
fill rows in descending coefficient order. With a total interval, the
unconstrained optimum fills positive coefficients only; clip its mass to
the feasible optional total interval before filling. Minimize by applying
the same maximum to negated weights. The construction reaches both bounds,
so they are sharp; mixing extremal completions gives every intermediate score.

The implementation keeps both paths in the tensor graph. At unique optima
each weight gradient is its optimizing cell mass; at ties the computation
selects a valid subgradient. Infeasible releases return zero bounds and a
false flag, not evidence for a zero score. Comparisons against computed sums
allow float64 relative roundoff only. A complete feasible table gives a
point interval. Removing evidence or widening margins can only expand
the completion set; neither endpoint is a newly observed transition.
