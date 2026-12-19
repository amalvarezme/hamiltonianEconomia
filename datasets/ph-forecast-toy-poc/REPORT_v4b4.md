# v4b.4 — The cost of requiring a robust sign

**The multifamily rule selected better explanations at the same reporting
rate, but released very few signs.** It released 1,266 of 18,432 active
interaction terms (6.87%). Of these, 1,003 had a supported sign under the
three declared families and 908 under the expanded reference. Neither
forecast availability nor output SHAP was restricted.

This is a synthetic study of the interaction channel, not a claim about the
causes of unemployment. The [design](PREREG_v4b4.md) was frozen before the
run. The [runner](evaluate_v4b4.py) reproduced the six admitted source fits
with zero discrepancy on the stored checks. It applied them without adaptation
to 16 new systems, each with 128 origins, three active inputs and three
horizons. The 16 systems are the units of comparison.

## Interpretation of the intervals

S is the original saturating perturbation, D splits the perturbation by
direction along the observed axis, and L localizes it in energy. For a
given fit, the interaction SHAP in family f has the form
$j+\sum_i a_i b_i$ with independent $|a_i|\leq0.8$. Its exact radius is
$0.8\sum_i|b_i|$. All three intervals contain the same canonical value $j$.
Thus their union U is the widest of the three for that fit. The hull over
six fitted models need not be a sharp union; it is not a confidence interval.
Release a sign only if the entire fitted hull lies above 0.01 or below −0.01.

X is the held-out energy shear. It never enters a reporting decision. The
expanded reference requires stability across U and X. A reference spanning
both material signs is ambiguous. Other cases within the threshold region
are unresolved unless the whole interval has one material sign. A report
is unsupported if the reference is ambiguous, unresolved or stably opposite.
Unsupported does not mean a known sign error.

## Primary comparison: same reporting budget

The matched S rule keeps its most confident signs up to U's count **within
each system**. Percentages are unweighted means of the 16 system-specific
unsupported fractions, not ratios of pooled counts. Gains are percentage
points of unsupported reports avoided, with paired 95% percentile intervals
from 10,000 whole-system resamples.

| Reference | Matched S | U | Gain [interval] | Systems favoring U |
|---|---:|---:|---:|---:|
| Three fixed-energy families (U) | 72.13% | 22.08% | 50.05 [43.20, 56.06] | 16/16 |
| Held-out energy shear (X) alone | 2.68% | 11.26% | −8.58 [−12.37, −4.78] | 1/16 |
| Expanded (U or X allowed) | 72.13% | 29.67% | 42.46 [35.25, 49.02] | 16/16 |

Both preregistered lower bounds for U and the expanded reference exceed
zero. This meets the stated matched-budget criterion. **It does not show
generalization to X alone.** The expanded target includes the three families
that shaped the rule; it is not independent external validation.

## What was withheld?

Pooled counts under the three-family reference, without a common quota
except for the matched S row. All rows score the same 1,604 stable, 13,267
ambiguous and 3,561 unresolved cells.

| Fitted rule | Released | Correct stable | Ambiguous released | Unresolved released | Wrong stable |
|---|---:|---:|---:|---:|---:|
| S | 5,504 | 1,485 | 3,432 | 587 | 0 |
| D | 7,196 | 1,520 | 4,997 | 679 | 0 |
| L | 1,861 | 1,006 | 728 | 127 | 0 |
| U | 1,266 | 1,003 | 139 | 124 | 0 |
| Matched S | 1,266 | 366 | 855 | 45 | 0 |

Relative to unrestricted S, U prevented 3,293 ambiguous and 463 unresolved
reports but lost 482 correct stable signs. Mean release fell 22.99 points
[22.31, 23.66]; leakage among ambiguous cases fell 24.64 [23.55, 25.67];
correct retention among stable cases fell 24.27 [18.12, 30.89]. The U rule
retained 70.36% of stable signs on average by system, or 1,003/1,604
(62.53%) pooled. Systems differed in the number of stable cases.

For X alone, switching from unrestricted S to U prevented 382 ambiguous
and 247 unresolved reports but lost 3,609 supported signs. Only 14 systems
had ambiguous X cases. For the expanded reference the corresponding counts
were 3,384, 432 and 422, with all 16 systems evaluable. There were no wrong
stable signs in these comparisons. U's fitted interval contained the full
reference interval in 36.15% of cells under U, 87.33% under X and 33.11%
under the expanded target. Good sign selection is not interval calibration.

### External sensitivity and horizon

Only 8.70% of all cells have a material sign throughout true U. When X is
also admissible this oracle ceiling falls to 7.74% (1,427/18,432). Of the
177 previously stable cells that lose stability, U reported 95. Among
the 1,266 releases, the expanded reference classifies 908 as correct,
212 as ambiguous and 146 as unresolved.

| Month | Cells | U released | Correct under U | Correct under expanded |
|---|---:|---:|---:|---:|
| 1 | 6,144 | 3 | 3 | 3 |
| 6 | 6,144 | 449 | 344 | 310 |
| 12 | 6,144 | 814 | 656 | 595 |

Month 1 has only 32 stable cells under U, versus 611 and 961 at 6 and
12 months. The absolute materiality threshold and accumulation horizon
matter. Do not interpret almost complete withholding at month 1 as
successful practical explanation.

## Why the held-out family is admissible

For shear parameter $|t|\leq0.4$, the metric $M_t$ has eigenvalues $1\pm t$.
At a midpoint, write $B=\omega K-\mathrm{diag}(r_1,r_2)$ and
$J_t-R_t=BM_t^{-1}$ by skew and negative symmetric parts. Then
$(J_t-R_t)M_tz=Bz$ and the ports are unchanged. The implicit midpoint
update is therefore identical. To check $R_t\succ0$, use congruence:

$$
M_t R_t M_t=-\mathrm{sym}(M_t B)
=\begin{pmatrix}r_1-t\omega&t(r_1+r_2)/2\\
t(r_1+r_2)/2&r_2+t\omega\end{pmatrix}.
$$

The first diagonal is at least 0.22. The determinant is
$r_1r_2+t\omega(r_1-r_2)-t^2\omega^2-t^2(r_1+r_2)^2/4$.
Both partial derivatives in the resistances are at least
$0.42-0.2-0.16(0.77)>0$. Substituting the lower bound 0.42 for both
resistances gives a determinant at least $0.42^2(1-0.4^2)-0.4^2(0.5^2)>0$.

The signed interaction Shapley value is $(a+bt+ct^2)/(1-t^2)$.
The runner checks both endpoints and every interior root of
$b+2(a+c)t+bt^2=0$, using the smaller-magnitude reciprocal root when
real and in range. A 41-point grid checked every bound. A separate
101-point direct matrix calculation for two origins per system and all
coalitions exceeded the computed bounds by at most 5.54e−14 (roundoff).

## Implication

Use the output attribution as the default and test a coarser explanation
for withheld signs. All four families here preserve the combined internal
field and the ports. That algebraic invariance does not guarantee accurate
recovery by a fitted network, or invariance when the port map changes.
The next falsifiable question is how often that grouped sign can be
recovered **among cells where the fine split was withheld**, before
considering a real panel.

The [result record](results_v4b4.json) includes counts per system and
horizon, interval examples from each first origin, paired estimates, source
discrepancy and file hashes.
