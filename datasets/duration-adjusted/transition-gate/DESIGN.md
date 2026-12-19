# Final synthetic screen: do transition signals unlock useful Hamiltonian bands?

This local diagnostic follows the fixed-center band ablation; it is not a managed
protocol revision or a forecast on GEIH. The target is people in search for at
least 12 stylized months at t+6 per 100 unemployed at t. The same shallow point
forecast, fitted on partial labels, is deliberately held fixed within each
network seed. Only the interval estimator changes. No new private data, compute
service, downloads, tuning on test, or manuscript claim is authorized.

## Generator and information

Use fresh paired regions (240 train, 100 calibrate, 200 test; independent seed
streams 851101/851107/851109) on the prior 66-month calendar and 48 forecast
origins. Retain three observed lags of unemployment, known near/long search,
and unknown-duration mass. Reset the toy dynamics rather than reuse the old
simulator: explicit monthly survival and entry by search age (0, 9, or 12),
including search carried into unemployment. Twin paths share region scale
and phase but may have different rates. Regional monthly survival means are
0.84–0.93 before seasonal variation, and future realized survival has a small
common random deviation plus binomial sampling. Entries are Poisson with
regional/seasonal means. Duration is masked preferentially for long search;
the label is a released lower/upper count, not the latent target. This is a
measurement analogue for Colombia, not a fitted national model.

At t, the observable scenario uses an independent historical auxiliary
sample: monthly matched transitions of 120 people at risk for retention and
a Poisson exposure of 0.30 for each entry age group. Only months t-6 through
t-1 enter a rolling estimate (transition through t). Take bounds of 1.65
standard errors plus 0.015 for retention and 15% of each entry mean for lag/
dynamics uncertainty; apply the frozen bands over t through t+5. These are
working dynamic ranges, not estimation confidence intervals or claims about
GEIH. The ideal oracle supplies the true six conditional means of retention
and entries (including known regime shift for this diagnostic only), never
a realized future stock, actual entry counts, survival draws, or target. It
still sees the same coarsened starting stock and uses the same calibration.

## Arms and scoring

- Plain: non-H ridge widths around the common shallow center, with the stock
  features only; fit downside/upside widths to released interval endpoints.
- Matched: identical ridge, augmented with the same availability-bound
  rate/entry estimates and range endpoints used by the observable H.
- Observable H: sharp range for the conditional-mean dynamics under the step
  boxes, then take its hull with the common center. The discrete Hamiltonian
  uses terminal search-age reward, a backward costate and endpoint controls.
- Oracle H: same H rule with oracle transition means. Measures headroom only;
  no assertion that this is globally optimal for the interval score.
- Cohort check: separately age and retain lower/upper initial and entrant
  cohorts forward. Require observed and oracle H raw endpoints to match up
  to 1e-10. Identical raw bounds imply identical calibrated bands; this is a
  non-H mechanistic comparator, not evidence of a unique Hamiltonian benefit.

Use the prior eight-unit model (seeds 41/67/89), three lags, last 24 train
origins, no regularizer for its center. Fit each ridge width on standardized
features with fixed ridge weight .03 times training rows, unpenalized intercept;
no tuning. Apply the same signed marginal calibration to every raw band with
one fixed origin and twin per calibration family (50 units; 90% rank 46,
seed 851123). Use the larger of the two one-sided residuals against the
entire label range, keeping the center and nonnegative lower endpoint.
No exchangeability or coverage claim under drift.

Stable test: report calibration and realized coverage, mean width, 90% interval
score and median MAE (smaller is better for the latter three). Use paired
bootstrap across test families (2,000 resamples, seed 851127), averaging
origins, twins and model seeds before resampling. Separate stress starts with
the origin-48 transition: mean retention rises by .07, carried-in entry means
by 35%, no refit. Score origin 48 for unseen shock and 48–59 for sustained
shift, not pre-shock months. Check onset observations and histories are paired.

Before scoring, freeze the source hashes, seeds, head/center fingerprints and
calibration offsets. Write the forecast artifact and its hash before reading
held-out outcomes for evaluation. Stable gate: calibrated H reaches at least
85% realized coverage, loses at most 3 percentage points, and has both strictly
lower width and interval score (paired upper 95% bootstrap bounds below
zero) versus both plain and matched bands. Apply the same oracle comparison
to diagnose headroom only. Report raw/calibrated metrics separately. Require
the absolute 85% coverage and 3-point tolerance versus matched for both
stress slices to support transport. If neither oracle nor observable clears
the stable gate, stop this forecast formulation; if only oracle does, seek
independent transitions, not more cross sections. If observable clears,
review stress and the cohort-equivalence result before considering real data.
Expected cost: seconds on CPU, local only, synthetic artifacts only.
