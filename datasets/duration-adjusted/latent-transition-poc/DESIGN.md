# Learn duration transitions before applying Hamiltonian reachability

Local synthetic follow-up, not a revision of the managed Smith protocol.
Target and center stay fixed: count in search for at least 12 months at t+6
per 100 initially unemployed. The question is where any interval gain comes
from: estimating rates, using a shallow latent representation, or propagating
those rates structurally rather than learning interval widths directly.

## Fresh paths, data contract and training

Reuse the previous simulator's seeded regional seasonal drivers, but resimulate
stocks with separate retention probabilities for ages 0–5 and 6+ months.
The duration contrast varies by region and time. Entries carry ages 0/9/12.
Stocks and auxiliary samples use separate RNG streams and are paired up to
shock onset. Observations are coarsened to the existing stock features and
interval-valued long-search releases. The auxiliary panel provides a noisy
age-stratum retention count (120 at risk per stratum per month) and entry counts
(Poisson, .30 exposure). The true rate schedules, realized stocks and future
auxiliary rows are excluded from forecast inputs. Future auxiliary rows from
completed trajectories are training targets in the training split, never
features at that origin. Keep the GEIH archives out of training and scoring.

Independent seed/family counts, in regions: 861101/240 train, 861103/120
scenario development, 861107/100 band calibration, 861109/200 held-out test.
A family consists of two regions; use one random origin/twin per dev or
calibration family. At each origin assemble three stock lags and six-month
history of auxiliary counts. Use a point net with 8 hidden units and three
fixed seeds (41, 67, 89), last 24 train origins, stock-only inputs, no H loss.
Freeze the center and hidden encoder for all arms.

Three rate estimators: (1) fixed last-six-month means projected flat;
(2) pooled, regularized multi-output regression trained to predict the next
six noisy retention/entry observations, using observed stocks and recent
auxiliary means; (3) same pooled estimator given the eight frozen hidden
features in addition. All regression features standardized; ridge penalty
.03 times training rows, unpenalized intercept. Clip only to valid probabilities
or nonnegative entry rates. All learning sees the same families and labels.
No age-specific recovery claim for Colombia or causal interpretation.

## Crossed comparisons

For each estimator, use identical origin inputs and predicted six-step means:

- Statistical band: direct ridge widths using the same origin features,
  latent encoding and estimated rates, around the common center. This is the
  matched non-H statistical comparator, fit against whole released endpoints.
- Structural band: add jointly sampled dev residual paths from future noisy
  auxiliary observations to predicted means. Preserve time/age/entry coupling
  in each entire residual. Propagate each of these explicit scenarios with a
  backward discrete Hamiltonian. The raw predictive candidate starts from
  the 5th percentile of the conditional lower endpoints and the 95th of the
  upper endpoints, then includes the same center. Keep min/max across finite
  scenarios separately as conditional scenario bounds on expected stocks,
  not predictive intervals or full support. Outcome noise and misspecification
  are assessed by held-out calibration, not claimed covered by the scenarios.
- Fixed box: historical rate ranges using the prior working margins for older
  retention and age-specific entries. Compare to fixed joint scenarios as a
  structural input diagnosis, not a pure covariance ablation (margin rules
  also differ). Require a separate forward cohort propagation of each frozen
  scenario to match backward endpoints within 1e-10.

Calibrate all statistical and structural bands on the same 50 independent
family rows using signed whole-release residuals and rank 46; no stress
refitting. Compare calibration and unobserved truth separately. At t=48,
with identical observed inputs at that origin, held-out test shocks raise
retention and carried-in entries. Report onset and sustained t=48–59 separately.
Evaluate true transition parameter errors only after predictions are locked.
Retention reported by young/older strata, entry reported for ages 9/12 with
rates in origin-normalized units. Independence of dev/cal/test splits and
onset input equality are required.

## Decision rule before results

Primary stable outcome: calibrated structural band must achieve at least
85% realized inclusion, lose no more than 3 percentage points versus its
matched statistical control and have both narrower width and a lower 90%
interval score (upper 95% paired family bootstrap bounds below zero; 2,000
draws, seed 861127). Learning value: compare pooled-joint to fixed-joint under
the same gate, and require lower older retention MAE and no higher carry-in
entry MAE. Latent value: apply the same comparison latent-joint vs pooled-joint
and recovery condition. Compare the resulting statistical controls descriptively
to identify gains unrelated to the method. Transport also needs >=85%
absolute onset/sustained coverage. Results do not establish a Hamiltonian-specific
advantage if the cohort check agrees. No extra GEIH downloads triggered by
synthetic results. CPU-only, expected seconds, no external side effects.
