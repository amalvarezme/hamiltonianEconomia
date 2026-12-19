# Adjusted duration datasets — Colombia first
This directory is a local research package. It does not overwrite the nine-country legacy panel, register a new approved Smith revision, or publish any data. The endpoint is prolonged search among unemployed people, not employer optimality or the national hiring-cost parameter of r02.

## Observed data
Start with `observed/observations.csv` and `observed/coverage.csv`. The former retains native periods, clocks, boundary definitions, quality, denominator-specific units, source and original value. Only thousands of persons are converted to persons. Never sum overlapping periods, totals and bins, shares and counts, or different clocks. Blank is not zero. The regional folders contain source-specific details, attribution, replay instructions and limitations. Files from restricted sources are not redistributed. Individual survey responses never belong in the combined output.
- `colombia/`: public OECD historical annual duration bins and a GEIH two-clock local-input adapter. They are different products. Never label annual OECD bins a measured quarterly GEIH series. With an authorized, weighted GEIH extract, use P7250 and min(P7250,P7320) on the same previous-worker support. Report first searches, unknown history, unknown weeks and the exactly-52-week boundary separately.
- `pacific/`: national ENOE and ENE products; Peru coverage/access specifically documented there. Do not splice Lima/Callao mobile quarters into a national series. Unspecified, approximate and imputed durations need their own labels.
- `europe/`: native Eurostat quarters and years, quality flags and missing bins; ALB is an annual benchmark only. The EU unemployment-duration clock and the Colombian search clock are not interchangeable.

The old `desempleo_largo_plazo_anual_pct` is excluded completely. The annual source column is empty in 189/189 rows despite numeric values on all 2,358 monthly rows. Also exclude Shimer-derived vacancy/separation proxies from independent validation. No original source files were filled retroactively.

## Synthetic data and claims
See `toy/DESIGN.md`, `toy/results/verdict.json` and `REPORT.md`. At the origin, data consist of aggregated age intervals (no future labels); range predictions, locks and later scoring truth are separate. Regional profiles share families; do not pool views or repeated scenarios as independent subjects. This matched observation experiment is about robustness to incomplete measurement. It does not fit any country or estimate a national transition probability. The European masks are actual; other observation mechanisms and the dynamics are stylized, documented assumptions.

## Reproduce
From this directory:
```sh
python3 -B integrate.py --output /tmp/new-duration-observations
python3 -B toy/reach.py --output /tmp/new-duration-toy
python3 -B toy/verify.py /tmp/new-duration-toy
```
Use fresh directories; the toy requires the local `lp_solve` command for independent LP verification. Source refresh is optional and separate from offline replay. Calendar periods of different vintages are not release-time histories.

## Current working problem and PoC
[Problem tree, pillars, falsifiable hypotheses, synthetic-to-real sequence, and country gates](study-design/CONCEPT-AND-POC.md) · [Audited six-month candidate origins](study-design/country-support.csv). This design distinguishes the proposed two-head neural test from completed duration audits and the historical r02 vacancy-cost hypothesis.

**Primary neural ablation:** [Colombia-style longitudinal synthetic PoC](neural-poc/REPORT.md). The tuned search-clock network selected no Hamiltonian penalty. This is a separate H-DUR2 test, not a new observed GEIH result.

**Band-only follow-up:** [Colombia-style synthetic test with fixed median](band-poc/REPORT.md), separate from the median regularization ablation. The Hamiltonian did not narrow the primary calibrated interval relative to the matched no-penalty control.

**Final transition-information screen:** [Observable and oracle six-month bands](transition-gate/REPORT.md). The calibrated observable H band was wider than the same-information statistical control; only ideal transition means improved the stable result, and a direct cohort calculation reproduced H endpoints.

**Learned-transition follow-up:** [Fixed, pooled and latent dynamics with joint scenarios](latent-transition-poc/REPORT.md). Pooled learned rates plus structural propagation improved stable synthetic bands; the latent features did not improve on the pooled band, and no method passed the unseen-shift gate.

**Public-only decision audit:** [Threshold utility, information sensitivity and retrospective GEIH scenarios](decision-poc/REPORT.md). Hamiltonian propagation settled more synthetic decisions than rate-only or loose accounting, but fewer than simple calibrated survival. Colombia's April-to-October scenario compatibility depends on the 52-week threshold; Mexico and Chile remain measurement comparisons only.
