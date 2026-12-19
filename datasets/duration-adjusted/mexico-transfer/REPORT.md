# First-release Mexico transfer audit: narrower than accounting, not than survival
**The descriptive screen did not pass.** On nine release-ordered six-reference-month forecasts the calibrated reachability range fully enclosed every target's nonresponse band. But the midpoint survival benchmark, calibrated on the same twelve earlier outcomes, did so with a narrower range. No claim of empirical superiority, independently verified Mexican behavior, or a policy effect follows.

| Method (same calibration dates) | Full / partial / disjoint | Mean width | Mean worst interval score |
|---|---:|---:|---:|
| Hamiltonian reachability | 9 / 0 / 0 | 15.74 | 15.74 |
| Accounting | 9 / 0 / 0 | 18.98 | 18.98 |
| Midpoint survival | 9 / 0 / 0 | **13.84** | **13.84** |
| Persistence of long-duration counts | 6 / 3 / 0 | 9.59 | 13.50 |

These are long-duration unemployed per 100 initially unemployed. The target month can have a different unemployment total than the origin. The observed range uses reported >12 months as its lower edge and adds all unspecified durations to its upper edge. Full containment means all durations consistent with those missing responses are inside the range, conditional on the survey estimates; partial overlap does not establish a hit. It does not account for sampling uncertainty or misreporting. Intervals for the reach method without local outcome calibration gave 7 full and 2 partial overlaps (mean width 14.38). Comparing unadjusted bounds to calibrated forecasts silently would be misleading.

**Capacity illustration.** At a hypothetical threshold of two places per 100 initially unemployed, the entire calibrated reach range lay above capacity once (Nov 2025 reference origin → May 2026 reference target). The target band was 3.40–9.17, also above two but straddling five. Across all nine forecasts the reach method never placed its entire range above five. This demonstrates how to read a conditional capacity signal, not that actual service demand exceeded capacity or what a program would achieve.

**Timing and interpretation.** Inputs are the 33 national archived INEGI ENOE first releases (see [source manifest](../pacific/mexico/sources.json)). Offsets used twelve Feb 2024–Jan 2025 reference origins and their matured six-month-ahead targets. Evaluation origins Aug 2025–Apr 2026 were issued Sep 2025–May 2026; their targets Feb–Oct 2026 were released Mar–Nov 2026. Only outcomes already public strictly before an evaluation issue were used for calibration. The 90% calibration order statistic is the largest of only 12 errors. Nine overlapping test origins are not independent replications. The archive had already been examined descriptively; this is a retrospective test, not a prospective publication-vintage challenge. The synthetic admissible continuation and entry ranges are working assumptions, not estimates of Mexican hazards.

**Next evidence needed.** A longer archive with blocked evaluation, independent continuation/entry information and authorized Colombian GEIH aggregates. Do not retune on these nine targets. For Colombia specifically, compare the two clocks over the same weighted population before judging the ranges.

[Design and endpoint](DESIGN.md) · [Scored intervals](results/evaluation.csv) · [All raw and calibrated summaries](results/results.json). Replay offline from this directory: `python3 -B transfer.py /tmp/new-mexico-transfer` (new directory) and `python3 -B -m unittest -q`.
