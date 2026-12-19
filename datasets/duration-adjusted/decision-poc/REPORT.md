# A two-clock decision audit, not a forecasting win

**Decision:** retain the descriptive Colombian measurement result and the
conditional scenario analysis. Do not claim that Hamiltonian propagation
gives better decisions than the simple survival comparator. It agreed with
forward cohort accounting and the mass LP. Do not reopen the neural or
national forecasting claims on this evidence.

## T1–T3 on new synthetic families

Matching the initial unemployment rate did not determine the future long
stock. In 320 twin families, putting more people near the duration threshold
raised the six-month target by an average **8.75 people per 100 initially
unemployed**. The two clocks gave identical results in the no-carry negative
control. The largest difference between backward support and LP endpoints
was **4.93e-9**.

At the illustrative threshold of **24 per 100**, the primary search-clock
results were:

| Stable, uniform missingness | Correct and conclusive | Indeterminate | Wrong |
|---|---:|---:|---:|
| Aggregate rate only | 0/640 | 640 | 0 |
| Duration accounting without retention | 0/640 | 640 | 0 |
| Hamiltonian range | 177/640 | 463 | 0 |
| Midpoint survival, calibrated on separate synthetic truths | 393/640 | 246 | 1 |

The structural range resolved **27.66 percentage points** more cases than
the rate-only and duration-accounting comparators (paired 95% interval
24.69–30.63 pp). It resolved **33.75 pp fewer** than calibrated survival
(31.09–36.72 pp fewer). It therefore fails the primary superiority gate.
Containment of in-set means checked the model, not its real-world coverage.
When the future shifted outside the declared constraints, the original
search-clock H range contained **0/640** outcomes; at threshold 30 it
gave eight false reassurances. At threshold 24 in this particular stress
test it gave only correct or indeterminate calls, which does not rescue the
failed containment or establish robustness.

**Which inputs matter?** Taking one input out of uncertainty at a time
changed the number of correct, conclusive cases at threshold 24 from
177/640 to **388** with ideal retention information, **333** with exact
carry-in entries, or **256** with exact initial eligibility. Under selective
duration nonresponse the baseline fell to **42/640**; exact initial
eligibility gave **256**, ideal retention **185**, and exact entries **156**.
This is a sensitivity ranking in the toy, not evidence of attainable gains
from a national data collection effort. With uniform missingness prioritize
retention; when duration nonresponse is selective the initial composition
can matter more. The oracle inputs are scored separately from the ordinary
forecast locks.

## Public GEIH illustration

Processed only the four previously authorized 2024 archives. All four
weighted national unemployment and eligible denominators matched the
previous frozen aggregates. The target population is unemployed people
aged 15–74 with qualifying prior employment. The elapsed six months are
represented by 26 stylized weeks, with 25 and 27 as sensitivities. Results
below use the search clock, counts normalized to the *origin* denominator,
and a quarterly retention assumption of .55–.85 with 0–4.4 eligible entries
per 100. Neither rate is a fitted Colombian parameter.

| Historical comparison | Threshold | Scenario range | Later observed logical range |
|---|---|---:|---:|
| January→July | At least 52 weeks | 4.40–19.33 | 8.21–9.60 |
| April→October | At least 52 weeks | 5.54–22.28 | 7.67–8.40 |
| April→October | Strictly more than 52 weeks | 5.44–22.05 | 4.24–4.97 |

The first two ranges are compatible with the later observations; the third
is **disjoint** under reported timing and these assumptions. The disjoint
April→October result holds with the shorter clock too, and across the
25–27-week sensitivity. This is a way to flag how a definition and a set of
assumptions can fail together, not evidence that an individual retention rate
was below .55. Logical bounds reflect age ambiguity and missingness, not
survey-design sampling variance. The scenario envelope is for conditional
expected stocks, not a prediction interval for realized survey totals.
Both observed origin-to-target spans overlap; neither is confirmatory
validation and no intervening month was interpolated.

### Explainability audit

The [explanation cards](explanations/CARDS.md) cover the 120 pre-existing
public scenario variants without changing the saved ranges. The
[machine-readable table](explanations/scenarios.csv) provides exact endpoint
decompositions, all five local derivatives and threshold contacts for
18, 24 and 30. Each derivative was checked against forward cohort
perturbations at both endpoints of every public scenario, and at 512 fresh
synthetic inputs. The [verification manifest](explanations/verification.json)
binds the code and public aggregates used. None of this requires the raw GEIH
archives.

For April→October, >52 weeks, search clock and 26-week aging, the broad
upper bound of 22.05 consists of 13.91 from the origin stock, 3.74 from
eligible entrants in the first quarter and 4.40 from the second. The lower
bound comes entirely from the initial stock since minimum entries are zero.
Holding the other ranges fixed and collapsing each group separately at its
midpoint, retention, entry and initial stock reduce width by 8.51, 7.48 and
0.64 per 100, respectively. These reductions are not additive, and the
ranking depends on the supplied assumptions.

Under the same scenario a quarterly retention floor of **52.56%** instead
of 55% lets the lower endpoint touch the top of the observed logical range.
Separately, the upper endpoint would touch the illustrative planning
threshold of 24 at a common retention ceiling of **90.12%** with other
upper-end inputs fixed. Crossing that boundary would change the conclusion
from “at or below” to “indeterminate,” not to “above.” Neither contact is a
measured Colombian rate. The decomposition and contacts can also be obtained
from the equivalent cohort recursion; they provide traceability rather than
an exclusive Hamiltonian advantage.

### Joint uncertainty and asymmetric retention

The [joint allocation](interaction-results/width-allocation.csv) collapses
each uncertainty group in all six possible orders and averages its marginal
width reduction (a Shapley allocation for **interval width**, not a variance
estimate or causal attribution). The allocations sum to the entire width.
The largest group did not change from the single-input midpoint diagnostic
in any of the 120 variants. It also did not change when fixing inputs at
25%, 50%, or 75% of their admissible ranges. Entrants lead in 66 variants
and retention in 54; these are design variants, not sampled observations
or national input-importance probabilities.

For the broad April→October, >52 weeks, search-clock scenario, the width
of 16.60 comes from 8.50 attributed to retention, 7.48 to entries, and 0.63
to uncertain origin eligibility (individually rounded). For the cases in
which the model's minimum is too high, the [joint frontier](interaction-results/joint-frontier.csv)
allows the two quarterly retention floors to differ. In this example, if
the first-quarter floor stays at 55%, the second must reach **50.24%** for
the lower bound to touch the observed range. The symmetric relaxation is
52.56% in both quarters. All other endpoints are held fixed; these are
tradeoffs between scenario assumptions, not evidence that either quarterly
retention rate took those values.

### External measurement comparison

For transfer, the existing 33 monthly Mexican ENOE aggregates produce
missing-duration-only widths **2.96–8.46 pp** for the reported >12-month
measure. In the eight Chilean ENE quarters, widths are **3.64–6.29 pp** when
using known dates only, and **0.65–1.78 pp** when allowing June as a proxy for
a missing month in a prior year. The latter shrinks the unknown category by
assumption, not by new observations. The same Chilean quarters are reused at
both thresholds; no independent timing support is added. These are country
measurement sensitivities, not evidence of comparable transition rates.

## Reproduction

Read the [protocol](DESIGN.md), [toy scores](results/summary.csv),
[paired verdict](results/verdict.json), [Colombian stocks](public-results/colombia-stocks.csv),
[scenario grid](public-results/colombia-scenarios.csv), and
[external measurement](public-results/transfer-measurement.csv).
Run from this directory with existing `lp_solve` and fresh output paths:

```sh
python3 -B -m unittest -v
python3 -B decision.py --output /tmp/fresh-decision-toy
python3 -B explain.py --output /tmp/fresh-decision-explanations
python3 -B interactions.py --output /tmp/fresh-decision-interactions
python3 -B public.py \
  --month 2024-01 "$HOME/Downloads/Ene_2024.zip" \
  --month 2024-04 "$HOME/Downloads/Abril 2024.zip" \
  --month 2024-07 "$HOME/Downloads/Julio_2024.zip" \
  --month 2024-10 "$HOME/Downloads/Octubre_2024.zip" \
  --output /tmp/fresh-decision-public
```

No downloaded survey record is written to the repo. Synthetic inputs and
truth stay reproducible locally; large raw synthetic CSVs are excluded from
Git, while summaries/locks are retained.
