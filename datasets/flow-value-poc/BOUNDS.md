# What two labor-stock snapshots identify

This is a **closed-cohort scenario**, not a transition estimator. Use the frozen
[ILOSTAT panel loader](../peer-coherence-pilot/panel.py) and its eligibility rules.
For each adjacent observed quarter, skipping a target flagged as a break, divide
its reported E/U/I stocks by their sum. This defines two marginal compositions
`r` and `c`, each totaling 1. The national working-age population, sampling
frame and people observed can change between quarters. Normalizing the stocks
does not link people or model entries, exits, attrition or sampling error.

## Sharp bounds under the scenario

For a nonnegative 3×3 table `F` with origin rows `r` and destination columns
`c`, the sharp cell interval is `[max(0, r_i+c_j-1), min(r_i,c_j)]`. Endpoints
for separate cells need not be jointly attainable. With positive margins the
table has four free dimensions. For `r_i>0`, divide the cell limits by `r_i`
to bound a row-conditional transition under the same assumptions.

Joint objectives are mobility `M = sum(F_ij, i != j)` and the signed contrast
`J = EU + UI + IE - UE - IU - EI`. The latter is the signed sum of pairwise
flows in the E→U→I→E orientation, not a stationary Markov-chain diagnostic.
Both objectives are linear, so their extrema occur at transportation vertices.
The row/column constraint graph is bipartite: a cycle in the positive support
would admit a zero-margin alternating perturbation in both directions and hence
could not be a vertex. A cycle-free support extends to a spanning tree; enumerate
the 81 spanning trees of the 3×3 graph and solve their edge masses by eliminating
leaves. Negative solutions are infeasible. Margins and witnesses use exact integer
units (a common denominator for stock shares, or thousands for published counts).
The tests also compare the extrema with exhaustive enumeration of small tables,
including zero margins. The minimum mobility is the net redistribution
`sum(abs(r_i-c_i))/2`; that does not determine total mobility.

## Colombia and the other pilot economies

[Summary](BoundsResults/summary.json): 1,677 eligible adjacent-quarter pairs in
19 countries, including 73 in Colombia. Both signs of `J` are feasible on
1,668 pairs (73 in Colombia); this describes the feasible sets, not actual moves.

For Colombia, **2025Q3→2025Q4**, the origin E/U/I shares are 58.669% / 5.148% /
36.183%; the destination shares are 59.681% / 4.669% / 35.650%. The sharp
mobility interval is **1.01–81.65%**, and the sharp signed contrast interval is
**−13.95 to +15.50%** of the hypothetical cohort. In the
[exact example](BoundsResults/examples.json), compare the independence table
`F = r cᵀ` with the table shifted along the reverse cycle. Subtract the same
amount from EU, UI and IE, and add it to UE, IU and EI. This leaves every row,
column, diagonal and total mobility unchanged (51.85%). Yet `J` reverses from
+0.49% to −5.01%, and the conditional U→E share moves from 59.68% to 77.51%.
No Colombian quarterly flow was observed or estimated. The separate
[historical Colombian benchmark](../international-labour-flows/COLOMBIA.md)
averages annual transitions for ten urban areas and cannot validate this quarter.

## Independent flows: what the penalty does and does not show

[Eurostat](../international-labour-flows/EUROPE.md) publishes counts from
weighted linked samples aged 15–74. For the 1,842 complete, eligible quarterly
count matrices from 34 countries in the frozen file, every observed cell, `M`
and `J` lie within the limits from that table's **own** matched margins.
Containment is a consistency check, not evidence for forecasting or for matching
ILOSTAT's cross-sectional margins. It excludes monthly tables and Costa Rica's
origin-conditional percentages, which do not supply joint counts.

Serbia **2025-Q4** has observed origin counts (2,856, 257, 1,878) and destination
counts (2,808, 277, 1,906), in thousands. The observed table moves 409 thousand,
with `J = +25` thousand. Adding five thousand on each forward cycle edge and
subtracting five thousand on each reverse edge preserves the margins and the
409 thousand moves, but yields `J = +55` thousand. It is a counterfactual,
not a second measurement. Both tables fit the same marginal targets exactly.

To score the pair, row-normalize each table to `P`, compute the stationary
distribution `π` of `P`, and reuse the published extract's
[diagnostic implementation](../international-labour-flows/matrices.py):
`κ = max_{i<j} |π_i P_ij - π_j P_ji|/(π_i P_ij + π_j P_ji)`.
Use the maximum on the 20 Serbia quarters in **2015–19 only** (0.11475) as a
fixed illustrative threshold. The observed and perturbed `κ` are 0.10877
and 0.21461; the squared excess penalty `max(0, κ-0.11475136925868576)^2` is
zero versus 0.00997. This demonstrates discrimination where stock fit cannot:
it does **not** show that a hard circulation cap is valid, or that a Hamiltonian
regularizer is preferable. Three of 26 later observed Serbian quarters through
2026-Q3 breach the same threshold (2020-Q2, 2022-Q1, 2024-Q3). Do not transfer
the threshold to Colombia or interpret the stationary weights as observed
cohort weights.

## Replay

From the repository root, offline:

    implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/flow-value-poc -p test_bounds.py -v
    implementations/peer-coherence-pilot/.venv/bin/python -B datasets/flow-value-poc/bounds.py

The default regenerates `BoundsResults/{summary,examples}.json` only; use
`--output <directory>` for an independent replay. Both reports use row-major
order EE, EU, EI, UE, UU, UI, IE, IU, II. Divide Colombia's integer entries
and bounds by `share_denominator` to recover cohort shares; `p_UE` is already
a conditional probability. Serbia's integer entries and bounds are thousands.
Summary medians are computed separately for each bound endpoint across eligible
quarters; they are not bounds for a pooled flow matrix.
