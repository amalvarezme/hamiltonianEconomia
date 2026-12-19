# When the unemployment-duration clock changes the conclusion
## A public-data measurement and Hamiltonian scenario audit for Colombia

**Status:** discussion draft for Smith, not a published successor or a
preregistered analysis. The managed [r02 forecasting proposal](../../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r02.md)
remains an unchanged antecedent. This draft changes the question; it does not
claim that its neural forecasting hypothesis passed.

### Problem and proposed contribution

A long reported job search may have started while its respondent still worked.
Likewise, the label “one year” may include or exclude reports at exactly
52 completed weeks. Those decisions change the current stock classified as
long-search and may alter what six-month scenarios are compatible with a later
public survey. A headline unemployment rate reveals neither distinction.

The two clocks are not new. [López (1988), especially table 6](https://www.repository.fedesarrollo.org.co/bitstream/11445/2447/2/Co_Eco_Diciembre_1988_L%C3%B3pez.pdf#page=19)
compared time searching and time without work using Colombian survey data.
The [Colombian Public Employment Service report for 2018–2019](https://www.serviciodeempleo.gov.co/wp-content/uploads/2025/08/Informe-duracion-desempleo-2018-2019.pdf#page=2)
already takes the shorter duration in GEIH, and the [Eurostat DURUNE definition](https://ec.europa.eu/eurostat/documents/203647/22778448/EU%2BLabour%2BForce%2BSurvey%2BDatabase%2BUser%2BGuide.pdf#page=59)
also uses a minimum. [DANE’s P7250 instructions](https://microdatos.dane.gov.co/index.php/catalog/819/variable/F66/V4428?name=P7250)
explicitly allow accumulated search before job loss. These precedents rule out
selling the clock distinction, the minimum rule, or duration analysis in
Colombia as new.

**Proposed contribution:** an auditable link from threshold classification
on the *same* GEIH respondents, through uncertainty in the initial stock and
feasible cohort transitions, to explicit changes in assumptions that alter
a scenario conclusion. The implemented examples report
separate one-parameter contacts and a joint retention frontier, not a globally
minimal policy intervention. This is a contribution to measurement and
explanation, not a new Hamiltonian solver, a first-use claim, or a claim of
predictive or causal advantage.

### Pillars and empirical questions

| Pillar | Question tied to evidence | What would limit the conclusion? |
|---|---|---|
| Measurement | On identical eligible respondents, how much does the ≥52-week long-search share change when the search clock is replaced with the shorter clock? What mass is at exactly 52, and what changes with >52? | Observations are weighted cross sections. Timing/missingness bounds are not confidence intervals; do not infer an annual pattern from four cuts. |
| Conditional dynamics | With assumptions fixed before evaluating the observed target bands, can a different cutoff change the compatibility of a six-month scenario? | Overlapping historical examples and incomplete survey uncertainty. A match does not validate transition parameters; a mismatch does not identify which parameter is wrong. |
| Explanation and falsification | Can each endpoint be decomposed and each contact reproduced with independent forward propagation? Can a simpler model be more useful for synthetic threshold decisions? | Agreement verifies arithmetic and shows equivalence; it is not unique-method novelty. Negative and shift results remain visible. |

These map to rows M1–M2, S1–S2 and E1–N1 in the
[claim–evidence matrix](CLAIM-EVIDENCE-MATRIX.md). They summarize existing
observations and tests rather than assigning them new confirmatory hypotheses.

### Design and mathematical object

The main population is GEIH respondents aged 15–74, currently unemployed
(`DSI=1)), with at least two consecutive weeks of qualifying prior work
(`P7430=1`), weighted by `FEX_C18`. Compare reported weeks of search (S)
with (min(S,L)), where (L) is the conservatively converted interval
since last qualifying employment. For any cutoff (h), their paired
classification difference is exactly (1[Sge h>L]) when both are known;
with ambiguous or missing responses, report lower and upper weighted
crossing shares. No inference about first-time seekers is implied. Use
≥52 weeks as the main operational definition and >52 as sensitivity,
not as interchangeable versions of an international calendar-month standard.

For the six-month scenario, (x_0) is the observed initial mass already
long-searching or able to cross the threshold if retained, expressed per
100 unemployed people at origin in the specified population. (q_j) is
quarterly continuation in that cohort pool, and (e_j) is the effective
entrant mass in quarter (j) eligible at the terminal threshold. The two
13-week steps are stylized; the established sensitivity varies aging over
25–27 weeks without interpolating surveys. The conditional expected target is

$$
 x_j=q_jx_{j-1}+e_j,qquad
 Y=x_2=q_1q_2x_0+q_2e_1+e_2. 	ag{1}
$$

The discrete control Hamiltonian for the terminal-stock objective is
(H_j=lambda_j(q_jx_{j-1}+e_j)), with (lambda_2=1) and
(lambda_{j-1}=q_jlambda_j). Extrema over the specified nonnegative
rectangular constraints are monotone and agree with an equivalent forward
cohort calculation and flow LP. The adjoint explains endpoint contributions
and marginal sensitivities; neither it nor the feasible stock range measures
causality, actual service take-up, or the probability of a particular scenario.

Use January→July and April→October 2024 as explicitly overlapping retrospective
illustrations and normalize future counts by the origin denominator.
The public survey intervals bound reported classifications, not
sampling variance. For the April example retain the exact-report comparison
and a separate stress analysis in which reports at 52 may straddle the cutoff.
Only if the applicable GEIH survey-design variables and variance algorithm
can be verified should design-based uncertainty be added. No simple-random
sample intervals or person linkage across monthly files.

### Results to carry into the article

1. **Measurement:** paired classification gaps in the four GEIH cuts and
   the concentration of reported duration at exactly 52 weeks. Mexico and
   Chile are external measurement sensitivities using native frequencies and
   definitions; not three equivalent forecasting tests.
2. **Explanation:** April→October compatibility differs between the inclusive
   and strict operational thresholds. Show both a dynamic assumption contact
   and the finite sensitivity to allowing reported 52 weeks to straddle the
   threshold. Other cases and the verified explanation cards stay available
   for reproduction, not as independent replications.
3. **Negative evidence:** with frozen center, the Hamiltonian band penalty
   selected zero in all primary synthetic runs. Pooled learned transitions
   helped under stable synthetic dynamics but failed the unseen regime break.
   In the final toy decision comparison, the Hamiltonian range was less
   decisive than calibrated midpoint survival. See the
   [decision audit](../decision-poc/REPORT.md) and [transition experiment](../latent-transition-poc/REPORT.md).

### Figure candidates and scope

1. **Two duration clocks and the 52-week reporting boundary.**
   [PDF](figures/fig01-clock-and-boundary.pdf) · [Preview](figures/fig01-clock-and-boundary.png).
   Panel a shows the difference in reported long-search shares, search-only
   minus the shorter clock, for the same eligible respondents. Segments
   denote logical bounds, not sampling confidence intervals. Panel b shows
   the weighted share of responses at each exact week 50–54 in the full
   eligible denominator for each month, not a share within those five weeks.
2. **How the cutoff changes a retrospective scenario comparison.**
   [PDF](figures/fig02-cutoff-compatibility.pdf) · [Preview](figures/fig02-cutoff-compatibility.png).
   April→October 2024, search-only clock, 26-week aging, broad hypothetical
   assumptions, and common April denominator. Both the inclusive and strict
   cases are shown. The reporting stress allows reports at 52 to straddle
   the strict cutoff; it extends only the later GEIH logical upper.
   Neither the observed ranges nor the conditional scenario ranges are
   confidence intervals. The stress is not an imposed correction.
3. **Joint retention frontier for the strict April→October case.**
   [PDF](figures/fig03-retention-frontier.pdf) · [Preview](figures/fig03-retention-frontier.png).
   The curve is where the model’s lower endpoint first touches the October
   logical upper. The lower bound no longer rules out overlap in the shaded
   area, with other bounds left unchanged. Highlighted points distinguish
   the original floors, the equal-floor contact, and the contact obtained
   by relaxing the second-quarter floor only. These are assumption values,
   not estimates of observed retention.

The vector PDFs keep an embedded text layer. All three passed the
figure-review checks for printed font range, background, margins, title
and detected raster overlaps at a 10 pt body and a test width of
343.711 PDF pt (345 TeX pt). They have not been placed in a
compiled article. Reproduce from this directory with Matplotlib 3.11.2:

```sh
python3 -B render_figures.py --output /tmp/public-search-figures
```

Use a fresh output directory. [Figure provenance](figures/provenance.json)
records source, generator and output hashes; no raw GEIH files are needed.

No additional empirical data, refit, managed Smith publication, or venue
submission is assumed in this draft.
