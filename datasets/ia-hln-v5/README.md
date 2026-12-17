# IA-HLN v5 · one observation, three possible conclusions

**Status:** standalone retrospective proof of concept. No official protocol,
paper or previous evidence was replaced. The selector acts on a masked
worker-transition table; it is not a request for confidential data or a
claim that an agency can release a cell.

**Finding:** in the primary replay, a fixed historical rule correctly
resolves 6,267 of 6,660 initially feasible rows. Adapting the choice to
the visible table resolves 6,376 correctly (+109, or 1.64 percentage
points). Accounting for this comparator substantially reduces the apparent
gain over random choice. A separate paired test does not establish any
forecasting advantage of the Hamiltonian response.

## Reproduce

Use the workspace root, with the existing local implementation checkout
`implementations/unemployment-forecast` at
`2cb8478e164321b88dc6b988ac2fe421a1544b9a` and its CPU virtual environment.
This is a dependency, not a copy of the v4 implementation. Input:
`datasets/international-labour-flows/cells.csv.gz`. Python and dependency
setup are the same as for the full v04 product. Source, input and output
digests are in [run.json](Results/run.json). No network or downloads required.

```sh
export PYTHONPATH="$PWD/implementations/unemployment-forecast/src"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
py="$PWD/implementations/unemployment-forecast/.venv/bin/python"
cd datasets/ia-hln-v5
"$py" -B -m unittest discover -s .
tmp=$(mktemp -d)
"$py" -B pilot.py --out "$tmp/replay"
diff -qr Results "$tmp/replay"
```

The command refuses an existing output directory. A run is complete only
with a final manifest. This machine reproduced all six files byte for byte;
hardware and software changes can affect floating-point results.

## Identification and acquisition

[Design and derivations](DESIGN.md) · [Policy counts](Results/geometry.json) ·
[Row-level decisions](Results/decisions.csv).

The 2023–25 primary panel contains 240 target country-quarters in 20 economies,
each with 28 mask occurrences. The masks reduce to 12 distinct templates.
Of 6,720 scenarios, 60 have no feasible completion. Keep them in the ledger;
do not give them a label. Before a query the remaining 6,660 comprise
631 strict directions, 3,657 identified zeros and 2,372 unresolved cases.
Only the latter receive a request. Zero refers to the residual directed
cycle, **not** to no worker movement, unemployment or forecast uncertainty.

| One-cell policy | Resolved | Correctly resolved | Strict direction | Correct direction |
|---|---:|---:|---:|---:|
| No extra information | 4,288 | 4,277 | 631 | 621 |
| Uniform hidden cell (expectation) | 5,673.33 | 5,656.83 | 990 | 977 |
| Historical mask rule | 6,283 | 6,267 | 1,112 | 1,097 |
| Adaptive grid (17) | 6,392 | 6,376 | 1,161 | 1,146 |
| Hindsight ceiling per column | 6,468 | 6,453 | 1,166 | 1,147 |

All denominators are 6,660. A resolution is a signed direction or exact
zero; a correct resolution also agrees with the full table. The hindsight
columns need not use the same cell. On the 1,988 unresolved rows with a
real choice among multiple hidden cells, the adaptive rule resolves 86.52%
versus 50.37% for uniform and a 90.34% hindsight ceiling. For the other
384 requests only one candidate exists. The first-hidden and uniform
off-diagonal controls are also reported in the JSON. The latter coincides
with uniform here. The historical comparator was added after initial
exploration, trained on 2015–20 only. No independence of mask rows is assumed.

After querying, 5,231 zeros, 1,137 negative and 24 positive declarations
account for the 6,392 resolutions. A further 264 remain ambiguous and four
new disclosures invalidate the box. Among resolved cases, errors rise from
11 to 16; all are outside the original compatible domain. On the 6,608
retrospectively compatible cases, no error occurred. Membership in this
subset is not known when issuing a certificate. The default grid is not
uniformly best: 9 and 33 points resolve 6,382 and 6,388 rows, respectively.
Using distinct templates once per origin gives 97.20% resolution for the
17-point grid, versus 87.60% uniform, on 2,855 initially feasible rows.

In the already inspected 2026 stress panel (59 origins, 1,652 rows), correct
resolutions are 1,014 without queries, 1,377.17 uniform, 1,523 historical,
1,540 adaptive and 1,557 in hindsight. Strict directions rise from 294 to
549. This is not independent confirmation. For the five naturally partial
origins, four intervals are exactly zero; the remaining example (Latvia,
2023 Q4 target) selects inactivity → unemployment. No completion was
available to evaluate that choice. These linked data do not constitute a
test of national monthly unemployment forecasts in Colombia.

## Matched forecast response

[Arm summary](Results/comparison.csv) · [Fit-level scores](Results/fits.csv) ·
[Epoch logs](Results/history.csv). Eighteen fitted models, 24 epochs each.
Each response has 762 nominal parameters with GRU and 930 with attention;
the within-family architecture, budgets and inputs are identical. Scores are
unemployment MAE in percentage points, averaged over all mask rows including
fallbacks, then seeds. The regression anchor is frozen across the query.
These are not the official v04 date-weighted estimates or original v4 head.

| Response | GRU before | GRU after | Attention before | Attention after |
|---|---:|---:|---:|---:|
| OLS anchor | 0.361261 | 0.361261 | 0.361261 | 0.361261 |
| Cayley (lossless midpoint) | 0.360346 | 0.359846 | 0.359787 | 0.358981 |
| Tanh | 0.360323 | 0.359801 | 0.359698 | 0.358799 |
| Softsign | 0.360567 | 0.360158 | 0.360062 | 0.359296 |

The maximum gap between the Cayley and its direct rational evaluator on
observed cycles is 1.39e−17 pp. The tanh comparator has slightly lower mean
error than Cayley for both encoders in both periods. No significance claim.
Each shape and encoder has the same primary issued counts (1,893 before,
3,483 after, pooled over three seeds), 30 and 45 erasures respectively, no
sign reversals. These are repeated decisions, not independent failures.

The **information policy**, not a unique energy law, accounts for the change
in identifiable states. A future test should lock the query policy before
observing new releases, compare against the historical rule at equal cost,
price incompatible requests and wrong certificates, and evaluate access
restrictions, privacy and actual delay. Plot signed coverage separately from
zero identification. Do not treat 95.98% resolution as forecast accuracy.

## Independent panel

A preregistered replay of the frozen selector on twelve economies outside
the cohort, with explicit request costs and an agency suppression
restriction, is in [panel/](panel/README.md). Its primary gain over the
historical rule is +1.90 pp (country-cluster 95% interval +1.14 to +2.58).
