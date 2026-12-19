# Decision usefulness of six-month reachability

New local toy battery. The estimand is conditional expected workers in prolonged
search two stylized 13-week steps later, per 100 currently unemployed with prior
work. No new neural fit. No positive claim about Colombian forecasts, program
take-up or causal impacts. Main Colombian search clock >=52 weeks, shorter
clock min(search, time since last work) on the same people. The thresholds 18,
24 (primary), 30 people per 100 are illustrative, not operational capacities.
At threshold T declare high only when lower > T, low when upper <= T, and
otherwise indeterminate. The truth follows the same strict > convention.

## T1/T2: controlled scenarios and matched decisions

Use 320 sealed independent twin families (seed 971109), 160 independently
simulated developmental families (971103), and 2,000 bootstrap resamples of
whole twin families (971127). Each twin has 100
hypothetical prior workers and the same current overall unemployment rate;
randomly transfer search age from below to near the cutoff in the heavier
twin. All else (rates, carry-in, uncertainty, reporting draws) is paired.
Three paired regimes: (i) no carry-in positive contrast in duration composition,
but negative control for the difference between clocks; (ii) carry-in search
under usual transitions; (iii) same published origin inputs as (ii), shifted
future retention/carry-in rates outside the declared set. Within usual
transitions, repeat with uniform and duration-selective missingness; treat
unknown ages as arbitrary, never zero or normal. Simulation is conditional
mean dynamics, not a sample of the GEIH.

In-domain quarters allow retention in a family-specific pre-origin range around
a shared random center, bounded by [.55,.85], and entry with age >=52 under a
family-specific nonnegative cap (typically around four per 100 per quarter).
Entrants with elapsed joblessness already >=52 aren't assumed for the toy:
their minimum duration starts from zero. New search age may be positive if
search began before job loss. Outside-set stress raises both upper limits.
The forecaster sees ranges, not realized rates or entry. Use fresh RNG streams,
freeze assumptions and models before final evaluation.

Compare backward H feasible endpoints, independent forward cohort recurrence
and a check using the existing mass LP on a preselected 24 families. Same
inputs and constraints for equivalent methods; agreement to 1e-4 in normalized
units required. Useful controls: raw interval accounting from the same duration
stock (remove retention constraints), and statistically calibrated two-sided
bands from (a) aggregate rate-only affine forecast and (b) same-information
midpoint survival with residual width. Fit the rate-only model on separate
seed 971101 (160 families); calibrate the statistical controls on first twin per
dev family using latent truth (favor the control) at 95% marginal rank. Train
on stable carry-in, uniform missingness only. Never recalibrate after stress.

Primary stable carry-in, uniform reporting, search clock, threshold 24.
Measure correct conclusive decisions, false high/false low and abstention
against latent conditional means. Pass for a control comparison only if more
correct decisions (lower paired bootstrap 95% difference bound >0) and no
more wrong decisions (upper paired bound <=0). Require all three controls to
pass for an unqualified decision-gain claim. Report wrong calls per origin and
also among conclusive decisions; list total false highs/lows separately.
T1 must verify greater known-stock/target differences in twins under equal
overall unemployment, and exact clock equality in no carry. In-box containment
is a specification test, not out-of-sample validation of real rates. Stress
and selective-missing results are separate, not searched for a favorable threshold.

## T3: information sensitivity, not achievable measurement accuracy

Starting from the same H rule and test origins, independently replace (one at
a time) the retention range, entrant range, or uncertain eligible stock by
its true value from the simulator, still preserving uncertainty about the
other two. These oracle interventions provide upper-bound diagnostics of
value of information under the model and are not forecast comparators.
Measure changes in width and the share of correct conclusive decisions across
the preset thresholds. Don't turn this into an estimate of the value of a
national survey or a causal claim. Bin counts and nonresponse in real
observations should remain separate from simulation parameters.

## Public retrospective scope

No real-flow estimation. Conditionally illustrate the same H logic on four
already authorized GEIH months using weighted admissible start stocks:
near {26–51 weeks} plus already long for the >=52 target; for >52 use 27–52
near with >=53 long. Preserve unknown or ambiguous ages and report matched
previous employment, ages 15–74. Use stylized 26-week aging alongside
25–27-week sensitivity. January→July and April→October are overlapping
historical examples, not independent tests. Freeze broad .55–.85 quarterly
retention and 0–4.4 eligible entrants per quarter per 100 at origin (assumptions,
not estimates); narrower halves and caps 0/2.2 are scenarios only, no fitting
or selection by outcomes. Apply the same entrant cap to each real clock, as
episodes of prior inactivity before entry are unknown; only the synthetic
no-carry condition fixes them to zero. Compare with the later observed logical
range in the origin denomination, not the later denominator. Report overlap
categories under these assumptions, not forecast coverage. For Mexico/Chile
check their native-clock grouping/imputation only. No downloads, raw exports,
or managed Smith revision in this experiment.
