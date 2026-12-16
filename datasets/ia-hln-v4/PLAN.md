# Frozen questions before the integrated v4 fits

This is a new exploratory design on **previously seen** data. No claim of a
preregistered trial, actual survey release order or causal effect. Use the v3
adapters and the same 20 countries, 393 training/65 validation/240 primary
targets/59 later targets. Keep the five natural incomplete cases separate.
Never count repeated masks as independent. Retain all results.

1. Does a strict joint certificate survive **re-encoding** after a disclosure?
   V3 tested hidden values only under the old mask's frozen weights. Here
   freeze the *structural* map by construction: use only the preceding three
   full tables through q−2 and a country term, excluding all of q−1. As it is
   revealed, the statistical forecast can change; the mapping from aggregate
   residual circulation to its pre-clipping U response cannot. Verify signs
   on the actual observed table and on all compatible single-cell refinements.
   This guarantee requires nonempty nested sets, not changes to earlier data.
2. Is there a checkable economic difference? Correctly identify a strict
   net triangle direction or certify zero; do not confuse the sum of three
   net balances with a directed cycle. Compare the conventional signed sum,
   previous-cell carry and independent edge conclusions against actual counts.
   Report false decisions, silent cases and performance on nonzero cycles.
3. Does the skew response help forecasts? Compare diagonal dissipation with
   regime dependence, pooled vs country effects, response without robust
   loss, free rational response and a simple slope. Use the same observable
   regression baseline. Retain the archived v3 no-flow results for context,
   not an identical experiment. Report MAE, correction size, wrong signs and
   intervals with interior extrema. The primary comparison is GRU joint
   versus OLS with v3's 0.020 pp and paired date-block screen. Both encoders,
   seeds and dates must be reported even for unfavorable differences.
4. Calibrate row tolerances using the empirical 99th percentile (higher) of
   absolute E and U origin minus previous destination gaps separately, and
   absolute fractional total drift, from pre-2015 consecutive eligible pairs
   of the frozen peers. These are sensitivity bands, not probability bounds.
   Apply all 28 pre-2015 templates per clean evaluation case. Train on full
   and cycling masks, select epochs on validation loss, never on later cases.
5. Include Colombia as a distinct stock-only identification problem using
   its actual margins, not pseudo-flow outcomes. Retain the prior separate
   national benchmark including lagged macro inputs. The primary linked
   panel cannot establish national forecasting gains there.

## Implementation and offline replay

At the root use the existing CPU environment (no installation or downloads):

```sh
D=datasets/ia-hln-v4
P=implementations/peer-coherence-pilot/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$P" -B -m unittest discover -s "$D" -v
work=$(mktemp -d)
TMPDIR="$work" "$P" -B "$D/experiment.py" "$work/replay"
diff -qr "$D/Results" "$work/replay"
```

The sole positional argument must be a new directory. The run uses the prior
[release loader](../ia-hln-v3/releases.py) and reconstructs the same training
OLS anchor from [v3](../ia-hln-v3/study_v3.py). That comparator retains its
own former input fallback (2 thousand, 2%); only the new **structural** layer
uses the newly calibrated box. Complete tables need no proxy. C2 and v3
do not train the v4 flow map. The v3 archive is read for a separate reversal
diagnostic. Its notion of a flow correction is different.

Both 8-wide history encoders receive only the first three complete tokens
through q−2 (P/E/U, two normalized shifts and target calendar); no table
into q−1 enters this step. The shared representation gets a learned, L2-
shrunk country deviation. Unseen economies get the shared component alone.
The regime proxy is tanh of absolute previous linked U change in pp, not a
classified crisis. It increases diagonal decay and skew offset. The response
is the incremental U correction relative to zero circulation. It does not
interpret the learned rotation as an observed current.

Pairs of full and cycling masked cases train by 75% selected-forecast squared
error and 25% worst-endpoint squared error of the raw U score, plus the
embedding penalty. The exact response interval contains all admissible
responses, not just endpoint evaluations. The validation choice minimizes
U MAE; the forecast decoder clips U, holds anchor participation fixed and
derives employment. See [settings](plan.json) and [runtime](Results/run.json).
AdamW decay .01; country penalty .01 times mean squared embedding. Seed
resets match within encoder. Pooled removes the country deviation; static
removes the regime term; erm removes the worst-endpoint loss. Linear uses
a learned slope times the measured cycle. Rational learns the numerator,
center and slope via the same rational evaluator with fixed unit state and
zero drive/decay; it is a functional control, not a disjoint function class.
Parameter utilization differs. A model predicting only zero change equals
the OLS baseline. No equal-capacity or universal superiority claim follows.
