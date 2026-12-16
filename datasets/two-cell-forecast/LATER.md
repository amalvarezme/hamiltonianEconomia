# Later-date stress: linked 2026 quarters

This is a retrospective transport check, **not independent prospective
confirmation**: this release's 2026 data were available to earlier analyses.
No 2026 examples enter estimation, selection, or tuning. The target is the
next-quarter unemployment rate of the matched flow-table cohort, not the
official national rate. Colombia has no linked quarterly labels here and is
not part of this check.

The same 20 countries contribute 59 country-quarters: 20 in Q1, 20 in Q2 and
19 in Q3 (Türkiye Q3 is unavailable). Each case requires five consecutive
eligible tables. Four history tables ending at the forecast origin supply
margin features; exactly two cells are revealed from the table into that
origin. The table into the target quarter supplies the label only.

## Replay

From the repository root, using the same local CPU environment:

```sh
D=datasets/two-cell-forecast
P=implementations/peer-coherence-pilot/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d)
"$P" -B -m unittest discover -s "$D" -p test_later.py -v
"$P" -B "$D/later.py" "$work/replay"
diff -qr "$D/LaterResults" "$work/replay"
```

The runner checks that the reconstructed 2023–25 keys, features, OLS anchors,
targets, margins and flows match the original panel. It refits the 36
configured networks on 2015–20, selects checkpoints and the validation-fixed
pair using 2021–22, and checks the unchanged 2023–25 prediction archive
before writing the 2026 result. The accounting slope reference is also replayed.
No trained weights or new source data are archived.

## Reading the archive

`LaterResults/scores.csv` gives optimal-policy, full and OLS predictions by
case and seed. `summary.csv` gives descriptive means across cases and seeds,
with MAE, design diameter, realized width, and absolute deviation from the
same model's full-flow score in percentage points. The best fixed pair in
hindsight minimizes mean design diameter over the stress sample; it neither
minimizes forecast MAE nor represents an implementable validation choice.
Uniform averages over all 36 choices rather than sampling a lucky draw.
`oracle_width` sees all nine cells and is not deployable. Width and diameter
refer to the range of the model score, not a prediction interval for future
unemployment. No significance test or bootstrap is reported: only three
target dates are available.

## Results

The frozen certified heads still obtained tighter bounds than any one fixed
pair, while the forecast ranking did not follow the width ranking.

| Certified head / policy | MAE (pp) | Diameter (pp) | Width (pp) |
|---|---:|---:|---:|
| GRU / adaptive minimax | 0.41141 | 0.03681 | 0.02227 |
| GRU / hindsight fixed | 0.41198 | 0.04296 | 0.02366 |
| GRU / uniform | 0.40550 | 0.07861 | 0.06234 |
| GRU / fixed to_U | 0.40129 | 0.09903 | 0.07858 |
| Attention / adaptive minimax | 0.40034 | 0.03685 | 0.02174 |
| Attention / hindsight fixed | 0.39993 | 0.06455 | 0.02812 |
| Attention / uniform | 0.39381 | 0.11458 | 0.09084 |
| Attention / fixed to_U | 0.39459 | 0.13278 | 0.11009 |

The certified heads lowered mean diameter 14% (GRU) and 43% (attention)
versus the hindsight fixed pair. The full-table MAEs were 0.41306 and 0.40040
pp; the common OLS MAE was 0.40542 pp. Uniform and fixed to_U beat the
adaptive minimax score on target MAE in both certified heads despite wider
bounds. The learned penalty was not uniformly helpful: the unpenalized
plain GRU had lower mean diameter (0.02978 pp) than the certified GRU,
and ridge gave a narrower mean diameter in both encoders. These results
support the measurement design, not general outperformance or a claim that
the penalty improves forecast skill.
