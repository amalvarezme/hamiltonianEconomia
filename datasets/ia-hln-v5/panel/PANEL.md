# IA-HLN v5 · frozen selector on an independent panel

Preregistered extension of the [v5 pilot](../DESIGN.md). This file, `panel.py`
and `test_panel.py` are committed before any panel outcome is computed. Only
eligibility counts per country were inspected beforehand. The run happens
once; a later change to this design is a new, separately labelled analysis.

## Panel

Eurostat quarterly NSA thousands for ages 15–74, the same frozen snapshot as
the pilot. Countries: every economy outside the frozen 20-economy cohort
(`releases.PEERS`) with at least one eligible target. A target quarter q in
2015Q1–2026Q3 is eligible when complete unflagged tables exist at q−4 … q.
The q−1 table is the disclosed object. These countries never entered any v4 or
v5 fit, validation choice, box calibration (peers before 2015 only) or score.
They share the calendar with the peers, so common shocks are not independent.
The 28 publication templates come from pre-2015 genuine releases of all
countries, as in the pilot, and every template is applied to every window.

## Frozen components

- Box: `joint.calibrate` on the peers' pre-2015 tables, unchanged.
- Selector: `disclosure.choose` with 17 midpoints (9 and 33 as sensitivity).
- Historical comparator: `diagnostic.learn` on the peers' 2015–20 training
  windows, exactly as in the pilot. It is not relearned on the panel.
- Other comparators: no query, uniform hidden cell (exact average), hindsight
  best cell (not deployable).

## Primary estimand and decision

Correct resolutions per initially feasible row: a row counts when its state
after the request is direction or exact zero and equals the state of the
complete table. Contradictory reveals and out-of-box truths earn nothing.

    Δ = (correct_selected − correct_historical) / eligible rows

Uncertainty: country-cluster percentile bootstrap, 10,000 resamples, seed
20261217, ratio of summed counts. Decision fixed now:

- **replicates** if the 95% lower bound exceeds 0;
- **reverses** if the 95% upper bound is below 0;
- **inconclusive** otherwise.

The pilot estimate (+1.64 pp primary) is not a threshold. Selected versus
uniform is a secondary estimand with the same procedure.

## Explicit costs

Each request costs λ resolutions, λ ∈ {0, 0.25, 0.5, 1}. Net value per
eligible row: (correct − wrong − λ · requests) / eligible, where wrong is a
decided state that disagrees with the complete table. Fixed policies request
on every unresolved feasible row. The cost-aware selector requests the chosen
cell only when its fraction of grid points that resolve the state exceeds λ.
That fraction is a decision heuristic, not a calibrated probability.

## Feasible release restriction

An agency is assumed unable to release a cell it suppressed as unreliable in
its own genuine partial releases dated before the disclosed table. The
restricted selector scores only the remaining hidden cells with the same
17-point rule; with none left it does not request. Countries without genuine
partial releases are unrestricted. This uses release flags only, never a
hidden value. Report the restricted selector with and without cost.

## Reporting

Per country and per period (2015–20, 2021–22, 2023–26): rows, states before
the request, requests, correct, wrong and incompatible counts per policy.
Report the three states (direction, exact zero, unresolved) before any
request. No neural response is fitted: unseen countries have no learned
deviation, and the Hamiltonian comparison (S3) is out of scope here.
Masks and windows are not independent observations; the country is the
resampling unit. No significance claim beyond the declared interval.
