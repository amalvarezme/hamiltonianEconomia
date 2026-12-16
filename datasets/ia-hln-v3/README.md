# IA-HLN v3 — when is a forecast correction's sign defensible?

**Finding.** On simulated incomplete Eurostat releases, checking the entire
admissible range can reject many more wrong sign assertions than ranking
corrections by size alone. This is a result about a model's own flow channel,
**not** the direction of unemployment, a transition estimate or a causal
explanation. A model without that channel was slightly more accurate on the
main simulation. Only five naturally partial windows were scoreable.

[Plan](PLAN.md) · [Actual releases](RELEASES.md) · [Geometry](GEOMETRY.md) ·
[Network and loss](MODEL.md) · [Settings](settings.json) · [Results](Results/summary.csv)

## Offline replay

From the repository root with the existing pilot CPU environment, no downloads:

```sh
D=datasets/ia-hln-v3
P=implementations/peer-coherence-pilot/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$P" -B -m unittest discover -s "$D" -v
work=$(mktemp -d)
TMPDIR="$work" "$P" -B "$D/study_v3.py" "$work/replay"
diff -qr "$D/Results" "$work/replay"
"$P" -B "$D/selective.py" | diff - "$D/Matched.csv"
```

The runner requires a new output directory. The last command reads the
archived predictions. See [run.json](Results/run.json) for input hash,
versions, masks in order and regression coefficients. Training: 393 windows,
validation 65, each repeated full / cycling partial / absent. Use 24 epochs
of full-batch Adam, LR .005, CPU float64, validation U MAE to select epochs
for 36 fits (two encoders × six arms × seeds 801–803). No fitting on 2023+.
The 28 pre-2015 partial templates contain 12 distinct patterns; repeated
patterns retain their empirical frequency. They are applied across countries,
not drawn from a model of local nonresponse. The historical cohort was
previously inspected. No up-to-date release timing or prospective test is claimed.

### Information and controls

The common anchor is a training-only regression using last-cell carry as an
input proxy, not the C2 regression with access to both sets of margins.
v3 has uncertain margins, release-dependent dissipation and worst-endpoint
loss. static removes only additional damping; damped removes only rotation;
free learns a direct state transition; plain removes only the robust loss;
no_flow retrains without the structural port **but retains the visible proxies
and their availability indicators**. An input is not a transition label.

Complete cases use observed rows. In partial cases, E and U origin counts
may differ from prior destinations by 2 thousand each and total by 2%; I
has only nonnegativity and total constraints. The exact stress sets both
tolerances to zero; wide doubles both, without refitting. Previous destination
figures are approximate proxies. No hidden destination total enters a feature.
Compare [the previous oracle-margin experiment](../two-cell-forecast/README.md)
only conceptually. A flag for low reliability does not bound the missing count.

### Forecast evidence, MAE in percentage points

| Information set | Windows × masks | Seasonal | OLS | GRU v3 | Attention v3 | GRU no_flow |
|---|---:|---:|---:|---:|---:|---:|
| Simulated partial 2023–25 | 240 × 28 | .48177 | .36461 | .36571 | .37005 | .36202 |
| Simulated partial 2026 Q1–Q3 | 59 × 28 | .43748 | .41517 | .41656 | .41943 | .41273 |
| Natural partial, pooled | 5 × 1 | .57105 | .53534 | .54020 | .56368 | .56080 |

On complete 2023–25 windows GRU v3 MAE was .35367; with the whole last
release absent it was .44382. Under strict equality, 78.45% of simulated
partial windows required statistical fallback; the default stress reduced
that fraction to 0.60%. Wider bounds admit more tables, not necessarily more
reliable estimates. For natural cases all five failed strict equality; all
five passed default compatibility. This is not evidence that any imputed
count is correct. The OLS input changes when fallback is triggered.

[Paired screen](Results/comparisons.csv): across the twelve main evaluation
dates, GRU and attention upper one-sided differences versus OLS were +.00167
and +.00717 pp. Both are below the exploratory +.020 margin; both point
estimates are worse than OLS. The original pilot's circular bootstrap uses
four-quarter blocks, 5,000 resamples and seed 1732 after averaging absolute
errors within each date over the balanced countries, masks and seeds.
Repeated masks do not create independent observations. The later three dates
and natural windows are descriptive only. Coherence is by construction for
every arm, not an improvement over an unconstrained network in this study.

| Natural target | Missing prior cell | OLS absolute error | GRU v3 mean absolute error |
|---|---|---:|---:|
| Estonia 2025 Q3 | EU | .87870 | .89608 |
| Croatia 2023 Q3 | EU | .74165 | .74534 |
| Croatia 2025 Q4 | EU | .35249 | .37043 |
| Latvia 2023 Q4 | IU | .57274 | .56207 |
| North Macedonia 2023 Q3 | EU | .13110 | .12708 |

Colombia has no such quarterly linked feed here. [National reference](Results/national_reference.csv)
retains a **different, already fitted** model with lagged macro variables,
education and masks. Its Colombian MAE is .79152 vs B2 .77173 and B3 .68447;
these are not v3 results. No linked explanation is asserted there.

## Post-hoc comparison at equal numbers of assertions

In simulation only, freeze the masked context, evaluate its learned linear
functional also on the hidden real table, and compare signs. This does not
run a second encoder on a complete release. When the hidden table belongs to
the assumed box, the sign is correct by construction. The empirical risks are
misspecification of that box and abstaining too often. A feasible box can
exclude the real table. Across 240 windows the default box contained 238 true
tables; no guarantee holds on the other two. All 59 later tables were inside.

[Matched comparison](Matched.csv), counted over mask × window × seed, **not
independent events**. In each split, encoder and seed, compare the same number
of declarations on compatible examples. Rank by absolute interval midpoint
or by smallest width; predict the midpoint sign. Ties use archive order.
These are diagnostic rankings with a retrospective quota, not online policies.

| Window / encoder | Issued / all replicas | Wrong v3 | Wrong largest midpoint | Wrong narrowest |
|---|---:|---:|---:|---:|
| 2023–25 GRU | 10,829 / 20,160 | 3 | 701 | 247 |
| 2023–25 attention | 10,892 / 20,160 | 1 | 417 | 202 |
| 2026 GRU | 2,652 / 4,956 | 0 | 188 | 56 |
| 2026 attention | 2,694 / 4,956 | 0 | 197 | 44 |

All three main GRU sign errors correspond to the same Czech 2024 Q2 target.
The decision is equivalent to requiring absolute midpoint greater than
half-width (up to numerical tolerance). It does not require a Hamiltonian.
A stronger next test should calibrate uncertainty using training histories
only and compare selective policies on previously unseen release vintages.

### Reading prediction files

Each compressed CSV contains all seed-level outputs; replica is one-based
within country-target and maps to the ordered masks in partial scenarios.
Blank means not applicable. observed is the visible-cell part of the latent
correction. Adding inferred_lo or inferred_hi gives its conditional endpoints.
shift is the selected pre-clipping correction, not necessarily the post-clipping
change. truth_shift is only an ex-post masked-context diagnostic and never
available for natural partial releases. inside refers to the assumed row and
total box, covered to the active score interval. applied requires a nonzero
shift; wrong_sign is conditional on issuing and having a reference. Empty
cells or disabled channels must never be interpreted as observed zeros.
