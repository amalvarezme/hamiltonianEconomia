# Sharp normalized net-cycle certificates

For an E–U–I transition table (F), set
(n=(F_{EU}-F_{UE},F_{UI}-F_{IU},F_{IE}-F_{EI})) and let (T) be the
total flow mass. The signed net bottleneck is
(kappa(n)=[min_i n_i]_++[max_i n_i]_-), with
([z]_+=max(0,z)) and ([z]_-=min(0,z)). It is the mass of the
conforming ring remaining after pairwise cancellation, with a negative sign
for the reverse ring. Mixed directions give zero. The reported quantity is
(100kappa/T) in percentage points, not a volume and not a forecast.

## Release and reduction

A completion keeps observed cells fixed and fills hidden cells with real
nonnegative masses. The released margins are origin-row intervals
([L_r,U_r]) and a total interval with strictly positive lower endpoint;
there are no column margins. The feasible set is compact and convex. We
compute the attained minimum and maximum; continuity and connectedness
imply that every value between them is attained. A strict positive lower
endpoint or strict negative upper endpoint (before floating-point tolerance)
certifies a common direction across all completions.

1. **Fixed budget, seven support directions.** At a feasible fixed (T),
   let (mathcal F_T) denote completions with that mass. The finite
   dimensional minimax theorem for a bilinear payoff on compact convex
   sets gives
   [
      max_{Finmathcal F_T}min_i n_i(F)
      =min_{lambdainDelta_2}max_{Finmathcal F_T}lambda^	op n(F).
   ]
   Fix any ordering of the three simplex coordinates. A cell in row
   (r) then has weight (+lambda_r,-lambda_{r-1}), or zero
   (cyclic subscripts). This ordering fixes which hidden cell in each
   row is best and the decreasing order of those best weights across
   rows. Thus the same greedy allocation (fill mandatory row floors,
   then allocate remaining mass in decreasing weight order up to row
   caps) maximizes support everywhere in that ordered chamber. Ties let
   the same selection remain optimal. The support is therefore linear
   on that chamber. Its vertices put equal mass on the first one, two,
   or three coordinates in the ordering and zero elsewhere: the
   convex coefficients of these vectors for a descending vector are
   (j(lambda_{(j)}-lambda_{(j+1)})), with (lambda_{(4)}=0).
   Across the six orders, these vertices are exactly the seven
   nonempty-subset averages. This removes the continuum of dual
   directions; taking the minimum of independently optimized *single*
   edges alone is not sufficient.

2. **Uncertain budget, a finite envelope.** For each nonempty subset
   (S), the unaveraged sum of its net edges has weights (+1,0,-1).
   Let (T_0) be the sum of achievable row minima and (x=T-T_0).
   Denote by (B_S) the subset sum after allocating the mandatory
   mass to the best cells, and by (P_S,Z_S) the optional capacity
   with best weights (+1,0). For every feasible (x) the unaveraged
   support is exactly
   [
       B_S+min(x, P_S, 2P_S+Z_S-x).
   ]
   The last branch subtracts one for every unit placed in a row whose
   best remaining coefficient is negative. Divide each branch by
   (|S|(T_0+x)) and take their lower envelope. Branches with equal
   normalized slope numerator keep only the smallest intercept:
   at most seven distinct branches survive. Each branch is monotone
   or constant in (x) by differentiation, so the maximum lower
   envelope is attained at a feasible endpoint or a pairwise branch
   crossing. The code evaluates these candidates in excess mass
   rather than reciprocal mass. This is not an endpoint-only rule.

3. **Signed extrema.** Write (A=max_Fmin_i n_i(F)/T) and
   (D=max_imax_F n_i(F)/T), where now (T) varies. The maximum
   of (kappa/T) is ([A]_++[D]_-): if (D<0) every completion has
   negative edges, and the least-negative maximum edge wins. If
   (Dge 0), some completion has nonnegative maximum edge, so only a
   positive bottleneck can beat zero. Compute (D) with the three
   singleton support envelopes and (A) with all subsets. Negate the
   orientation to get the lower endpoint. Scaling by 100 comes last.

## Checks and scope of the contribution

For the fixture with E→U mass (xin[1,8]), U→I mass 4, I→E
mass 8, and other cells zero, the upper bound is 25 pp at (T=16).
Testing only the feasible endpoints (T=13,20) would report at most
20 pp. Conversely, when only the three forward cells are hidden and
their exact total is 9, each edge's separate normalized maximum is
100 pp, while the joint upper cycle bound is (100/3) pp. Independent
vertex enumeration verifies the endpoints on released views of Germany,
Italy and Poland's 2024-Q1 real Eurostat tables and 32 seeded small
polytopes. That oracle partitions each completion polytope by all
net-zero and net-tie planes; the numerator is linear on each resulting
cell, and a ratio of affine functions with a positive denominator has
its extrema at cell vertices. This is independent of the greedy and
minimax reductions.

Pairwise cancellation, bottleneck cycles, minimax, and linear-fractional
optimization are not new individually. General linear-fractional
programming can solve the same problem by splitting into sign cases
and introducing a bottleneck variable. The distinction demonstrated
here is a specialized exact certificate using seven directions and
at most seven branches of one-dimensional support, which avoids a
general solver and exploits the specific row/total release geometry.
It is distinct from the v3 linear support interval and does not
establish a claim of priority, integer-table sharpness, sharpness
under simultaneous row and column constraints, forecasting gains, or
measurement of an unreleased national transition table.
