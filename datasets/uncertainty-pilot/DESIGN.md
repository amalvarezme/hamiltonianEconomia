# Better prediction intervals for PSANH: development pilot

Operator, 2026-12-24: "revisa y explora que tenfamos la estimacon de incertidumbre en nuestro modelo y si hay manera de mejorar dicha estimacion".

**Known before this was written.** On 2023 to 2025 the published 90% intervals (absolute errors by horizon and group, all earlier folds, equal weights) covered 96.3%, above 95% in all four groups, with a mean width of 2.76 pp. The likely cause, pandemic errors in the calibration set, was named from that result. So any gain on 2023 to 2025 would be exploratory. This pilot does not read those years.

**Forecasts.** Seed-mean PSANH of `datasets/path-pilot/runs` (folds cut by the origin, 2012 to 2022).

**Timing.** The interval issued at origin o uses only errors whose target quarter is o or earlier.

**Candidates** (nominal 90%, nothing tuned):
- A, current: absolute error, by horizon and group; horizon alone below 20 errors.
- B, scaled: absolute error over the economy's scale, by horizon. The scale is the seasonal-naive root mean square on targets up to the origin (floor 0.1 pp), pandemic targets left out.
- C: A with pandemic targets (2020Q2 to 2021Q1) weighted by 1/kappa2, the weight the loss of PSANH already gives them, estimated on data up to the origin.
- D: B with the weight of C.
- E: D with weights that also halve every 12 quarters.
- F: D with the level adapted by group and horizon after each resolved quarter (adaptive conformal inference, step 0.05).
- G, own errors: absolute error over the economy's own recent error, a mean over its resolved errors at that horizon shrunk to the group's mean with the weight of 8 pseudo-errors, with the weight of C.
Path bands (all four quarters inside): the largest scaled error over the horizons, for A's scale by group, for B, D and G.

**Rule.** Score: mean interval score (width plus 20 times the distance outside), in pp. Selection on targets of 2015 to 2019, before the pandemic, where C equals A and D equals B: the lowest score among those covering 85 to 95% in each of the four groups; if none does, the lowest score among those covering 85 to 95% overall. The pandemic treatment cannot be selected there, so C, D, E and F are read on origins from 2021 Q2 to 2022 Q3. The chosen one is confirmed there if its score is below A's and its coverage is within 85 to 95%. Errors of 2020 Q2 to 2021 Q1 are reported, never selected on.

## Outcome (2026-12-24)

- **Rule.** F had the lowest score on the selection targets (3.515 against 3.736 for A; difference -0.221, economy bootstrap [-0.713, +0.313]). It was not confirmed on origins 2021 Q2 to 2022 Q3: 4.863 against 3.747. No candidate replaces A.
- **Pandemic weight.** C narrows the later intervals (2.74 against 2.96 pp) and lowers their coverage from 92.0 to 87.6%, with the same score (+0.038 [-0.075, +0.182]). It moves the intervals along the trade-off; it does not improve them.
- **Failures common to all.** Every method covered 65 to 74% of the pandemic quarters, and at least one economy stayed under 71% in every window.
- **Paths.** The separate intervals of A held all four quarters of a path 84.3% of the time on the selection targets; its simultaneous band held 91.2% there and 92.0% later (75 paths), and is wider.
- **Added after these results** (`pilot.py combined`): the same methods on the combined PSANH. With method A its score is 3.445 against 3.736 (width 2.79 against 3.02 pp) on 2015 to 2019, and 3.708 against 3.747 later. G reached 3.097 on the first window and lost to A on the second (3.897 against 3.708).
