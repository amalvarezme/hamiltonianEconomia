# IA-HLN v5 · independent panel findings

**Status:** one preregistered run of the frozen selector. The design,
code and tests ([PANEL.md](PANEL.md)) were committed in `2107df4`
before any panel outcome was computed; this file reports that single run.
Local, retrospective and exploratory: no managed revision, protocol,
paper or earlier result changed.

## Panel

Twelve Eurostat economies outside the 20-economy cohort: BGR, DNK, ESP,
EST, FRA, GBR, HRV, IRL, LUX, LVA, MKD, SVK. 278 target windows
(2015Q1–2026Q3) × 28 templates = 7,784 rows; 630 are infeasible under the
peer-calibrated box (581 of them Spanish), leaving 7,154 eligible rows.
Before any request: 986 strict directions, 3,262 exact zeros, 2,906 unresolved.

## Primary result

| Estimand | Estimate | Country-cluster 95% interval | Preregistered verdict |
|---|---|---|---|
| Selected − historical comparator, correct resolutions per eligible row | +1.90 pp | [+1.14, +2.58] | **replicates** |
| Selected − uniform hidden cell (secondary) | +11.26 pp | [+10.53, +11.99] | replicates |

Correct resolutions: no request 4,237; historical rule 6,538; selected
6,674; hindsight ceiling 6,724. The pilot's primary gain was +1.64 pp.
Ten countries gain, ESP and GBR gain nothing and MKD loses two rows.
Grid sensitivity: 6,655 (9 points) and 6,690 (33 points).

Wrong assignments, decided states that disagree with the complete table
because the truth lies outside the assumed box: 11 with no request,
14 historical, 18 selected. Selected requests ending in a contradiction:
7, versus 9 for the historical rule.

## Explicit costs

Net value per eligible row: (correct − wrong − λ·requests) / eligible.

| λ | No request | Historical | Selected | Cost-aware selected |
|---|---|---|---|---|
| 0 | 0.591 | 0.912 | 0.930 | 0.930 |
| 0.25 | 0.591 | 0.810 | 0.829 | 0.828 |
| 0.5 | 0.591 | 0.709 | 0.727 | 0.728 |
| 1 | **0.591** | 0.506 | 0.524 | 0.591 (no requests) |

Up to λ = 0.5 the selector has the highest net value. At a price of one
resolution per request, requesting every unresolved row is worse than not
requesting. By construction, the cost-aware rule then stops, since no
grid fraction exceeds 1. The cost-aware threshold rarely changes the choice
at lower prices.

## Feasible release restriction

Seven agencies (BGR, EST, HRV, LUX, LVA, MKD, SVK) had suppressed cells
before the disclosed table. Excluding those cells blocks 505 of the
selector's 2,906 requests. The restricted selector resolves 6,303 correctly:
2,066 more than no request, but 371 fewer than the unrestricted selector and
below the historical rule, which ignores the restriction. The cost-aware
restricted selector's net value is
0.879 at λ = 0, 0.789 at 0.25, 0.700 at 0.5 and 0.591 at 1 (cost-aware).

## Limits

- The countries are new, but the calendar is shared with the peers, so
  common shocks are not independent; the country is the only resampling unit.
- Masks are pre-2015 templates, not real requests to an agency. The
  restriction is a release-flag proxy, not an agency's stated policy.
- The selector's grid score is a heuristic; costs are declared prices, not
  estimated ones.
- No neural response was fitted; Hamiltonian necessity (S3) is not tested.
- The rows are not independent observations, and no inference beyond the
  declared interval is claimed.

## Reproduce

From the workspace root, with the pilot's environment:

```sh
export PYTHONPATH="$PWD/implementations/unemployment-forecast/src"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
py="$PWD/implementations/unemployment-forecast/.venv/bin/python"
cd datasets/ia-hln-v5/panel
"$py" -B -m unittest discover -s .
tmp=$(mktemp -d)
"$py" -B panel.py --out "$tmp/panel"
diff -qr Results "$tmp/panel"
```

A second run on this machine reproduced all four files byte for byte
(13 s). The pilot's own replay remained byte-identical after this folder
was added.
