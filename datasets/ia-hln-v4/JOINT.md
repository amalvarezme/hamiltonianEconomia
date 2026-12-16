# What survives a release revision?

**Object.** The measured direction is now an attribute of a weighted labor
table, not the sign of a hidden neural activation. Cancel both directions
of each employment (E), unemployment (U), inactivity (I) pair. A positive
net triangle exists exactly when the three residuals EU−UE, UI−IU, IE−EI
are positive; the weakest edge limits its size. Define a negative triangle
by reversing all edges. Mixed orientations or any zero edge imply zero
triangle. No assumption of equilibrium or claim of individual round trips
is involved. The sum of the three residuals can be nonzero without a triangle.

## Joint result

Let B be the nonempty set of completed real tables from the release with
positive lower population bound, interval constraints on origin masses and
total, and visible entries fixed. Let k(F) be the signed net bottleneck
normalized by F's own population, in percent. Fix the history strictly
**before** the partial table. Let d(k) be the one-step scalar effect of
replacing zero by k in a skew connection, keeping that history fixed.
The history mapping deliberately never receives today's mask or today's cells.

1. By [the ordered support argument](BOTTLENECK.md), k(B) is exactly [a,b].
   On the simplex each ordered chamber reduces to subset vertices. Unlike a
   fixed-mass max–min problem, retain the common total while intersecting the
   seven envelopes **before** maximizing their ratio. In the 1-to-8 fixture,
   independently maximizing each subset average divided by T then taking the
   minimum gives 30 pp: the pair (variable edge,4) peaks at 12/(2×20).
   The true joint maximum is 25 pp; checking only endpoint totals gives 20.
   Neither shortcut is exact.
2. The [midpoint response](CAYLEY.md) is continuous and has a strictly
   positive denominator. Evaluate both endpoints and every in-range real
   stationary point to obtain [l,h]. Every value in this interval is realized
   by a feasible table: the table polytope is connected, k is continuous,
   and every input to d between the k endpoints is attained. The joint set
   is the **curve** {(k,d(k)): a≤k≤b}, not the rectangle of the two ranges.
3. Assert a nonzero direction and forecast contribution only when both
   intervals exclude zero. Issue the effect closest to zero. Among scalar
   corrections guaranteed to have the same sign and not to exceed the
   absolute full correction for any completion, this one has greatest
   magnitude. The worst squared residual over completions is the larger
   squared residual at l and h. Reported changes are pre-clipping effects.
4. If B' is a nonempty subset of B after disclosure, its two ranges are
   subsets of the initial ranges. Neither strict sign can be withdrawn and
   the conservative magnitude cannot decrease. A changed total definition,
   revised prior histories, re-estimated model, or a realized table outside
   the initial box invalidates that implication. Crucially this is about
   **the structural correction**. The statistical anchor may and should
   change as observations arrive. The unemployment forecast itself need
   not move monotonically. All numerical tests use 1e−9 pp tolerance.

**Why interior optimization still matters.** The rational response difference
has a numerator factored as k times a linear polynomial. On an interval of
strictly one sign in k, two strictly same-sign response endpoints thus already
certify that sign. Do not credit the second optimization for those sign tests.
It is needed for a sharp magnitude range and robust loss. With zero offset,
unit first-coordinate state, second-coordinate readout, no forcing or decay
and gain two, d(k)=2k/(1+k²). Over [0.5,2], endpoint-only yields [0.8,0.8]
but the true range is [0.8,1]. The same formula illustrates the danger of
inferring a sign under a change of weights: a readout which flips sign
when its mask changes reverses every nonzero indication even though each
fixed-mask calculation is correct.

**Jury witness.** Start from a 3×3 table with every entry 100. Add five to
each clockwise off-diagonal cell, subtract five from every reverse one.
This preserves both margins, the diagonal, bilateral volumes and total
mobility but changes k from zero to 100×10/900 pp. Two responses with
zero offset, no forcing or decay, unit first state and second readout and
different positive gains 1 and 2 both fit a zero correction at k=0. On the
shifted table the effects are different. In a release containing both
possibilities (diagonal 100 fixed, rows 300, total 900, all other cells
missing), both responses actually reach one, so that example **alone**
would not separate their worst-case penalties. A tighter released witness
fixes all cells at 100 except EU, UI, IE; each row lies in [100+100+95,
100+100+105], total in [885,915]. Now k ranges from −500/885 to 500/915.
Both responses are increasing throughout this interval; at zero target
residual the maximum squared effect is strictly larger for gain two.
Thus the risk term can distinguish equal fits for a checkable measurement
reason, not free costates. This is a modeling preference for robustness,
not a revealed labor-market law. The two witnesses answer different questions.

## No strict direction from stocks alone

For normalized given origin and destination margins r,c, let d=r−c. In
a three-state table every possible edge-net vector is
(z,z+d_U,z−d_E). Let v=(0,d_U,−d_E). A fully positive orientation requires
−min(v) < z ≤ min(r−v), since each net outflow is at most its origin.
Conversely any such z is attained by setting the three forward flows to
z+v, all reverse flows to zero, then filling the diagonal with remaining
mass. Column sums follow from the three net balances. Thus the sharp positive
limit is max(0,min(r−v)+min(v)); swap r,c for the negative magnitude.
A zero-cycle completion always exists: send only surpluses to deficits and
retain the rest. This is separate from the partially released problem with
unknown destination totals. It explains the Colombian stock-only limit.
The test suite enumerates all five-unit tables to check both bounds.

## What is and is not new

The narrow proposed contribution is a solver-free composition for a **normalized**
signed statistic with uncertain total, a skew-mediated rational response and an
architectural invariance under re-encoding. A generic optimization approach is
possible. Zero-exclusion, bottleneck definitions, passivity, robust losses and
abstention are not individually claimed. The conjunction is falsified by a
feasible completion violating the reported ranges, a strict sign reversal with
nested compatible releases, or an equivalent earlier result. This is separate
from a test of predictive gains.
