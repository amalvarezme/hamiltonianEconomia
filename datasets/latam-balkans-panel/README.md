# Quarterly labour markets: Latin America and the Balkans

This retrospective comparison treats countries as peers. It is not a Colombia-centred study.
The two fixed groups are Chile, Colombia, Dominican Republic and Uruguay vs North Macedonia,
Montenegro and Serbia. They are selected cases, not representative samples of entire regions.
Use calendar quarters 2015-Q1 through 2025-Q4: after the Dominican survey change, through
the last complete year shared by this release. No monthly expansion, first-release claim or imputation.

## Files

- [countries.csv](countries.csv): 308 unique country-quarters (44 per country), both sexes, age 15+.
  The three published rates and five published stocks are complete. These are survey estimates
  from the same source per country, not eight independent measurements.
- [contrast.csv](contrast.csv): quarterly arithmetic means of country rates in each group.
  Every country has weight 1/4 or 1/3 in its own group. Gap = Latin America minus Balkans,
  in percentage points. These are **not** ratios of pooled counts. Check identities at the
  country level, not on the regional means: a mean of products need not equal a product of means.
- [strata.csv](strata.csv): the other eight age/sex cells per country-quarter. T/F/M denote total,
  female and male. Ages 15+, 15–24 and 25+ overlap; do not count the totals as extra observations.
  Missing unemployment for women aged 15–24 in Montenegro in 2025-Q3 stays blank.
- [eurostat.csv](eurostat.csv): separate diagnostic series, not features in the balanced panel.
- [audit.json](audit.json): coverage, discontinuities, accounting checks and output hashes.
  [raw/manifest.json](raw/manifest.json) lists query URLs, UTC retrieval times and SHA-256
  of each **decompressed** input. Match a national cell by country, survey, quarter, sex and
  age within the table below. Original notes and quality codes are retained in the raw files.

## Variables and sources

[ILO, ILOSTAT Labour Force Statistics](https://ilostat.ilo.org/databases/lfs/), quarterly,
not seasonally adjusted. All series in the first five rows end in `_SEX_AGE_*_Q`.
Rates are percentages (0–100), stocks in thousands of people. No mixing surveys or replacing
published rates with functions of the other targets.

| Fields | Source indicator prefixes or table |
|---|---|
| participation_pct, employment_pct | EAP_DWAP, EMP_DWAP (RT; working-age denominator) |
| unemployment_pct | UNE_DEAP (RT; labour-force denominator) |
| population_k, labour_force_k | POP_XWAP, EAP_TEAP (NB) |
| employed_k, unemployed_k | EMP_TEMP, UNE_TUNE (NB) |
| inactive_k | EIP_TEIP (NB; outside the labour force) |
| lf25_total_k, lf25_{ltb,bas,int,adv,x}_k | EAP_TEAP_SEX_AGE_NB_Q for 25+ total; EAP_TEAP_SEX_AGE_EDU_NB_Q by education (ISCED 0, 1–2, 3–4, 5–8, unknown) |
| u_lt6_k, u_6to12_k, u_ge12_k, u_unknown_k, u_lt1_k | UNE_TUNE_SEX_AGE_DUR_NB_Q, months of unemployment, age 15+. Under 1 is part of under 6, not an extra bin. |

The signed identity_gap_pp is employment_pct − participation_pct × (1 − unemployment_pct/100).
Maximum absolute residual: 0.0011712 pp. This is a consistency check, **not** model performance.
The advanced_lf25_pct extension is 100 × advanced / total adult labour force. It is available
in 296 cells and 34 common quarters. Keep missing values and compare variants on identical origins.
Do not use same-quarter target components as forecast inputs. The snapshot has no release history.

Flags identify the field: B = break, U = low reliability. Extension flags are separate.
break_flag also includes Eurostat breaks in the [prior cross-check](../colombia-contrast-panel/breaks.csv)
for Montenegro (2019-Q1 and 2021-Q1), North Macedonia and Serbia (2021-Q1). Review these
before estimating changes. Harmonized age codes do not eliminate national survey differences.
Do not substitute local headlines or join education/duration to the 15+ base as if denominators matched.

[Eurostat labour transitions](https://doi.org/10.2908/lfsi_long_q) use total sex, NSA,
THS_PER (thousands), EMP/UNE/INAC from previous to destination quarter. They are linked-survey
estimates, not individual records or the ILOSTAT stocks. [Job vacancies](https://doi.org/10.2908/jvs_q_nace2)
are NSA, NACE B–S, all sizes: JOBVAC posts and JVR percent, only available for North Macedonia here.
Keep source status (b = break, u = low reliability) and JSON-stat raw_index. No substitutes for
unobserved transitions or vacancies. See [Eurostat re-use](https://ec.europa.eu/eurostat/help/copyright-notice)
and [ILO attribution](https://ilostat.ilo.org/about/dissemination-and-analysis/). Derived tables are
the authors' calculations; no external publication or third-party endorsement is implied.

## Reproduce

From this directory, Python 3.10+ standard library only:

    python3 -B build.py /tmp/labour-rebuild
    python3 -B -m unittest -q test_panel

The offline builder checks input hashes first. With no output argument it regenerates the local
CSV files and audit. For a separately authorized public refresh, run
`python3 -B fetch_snapshot.py NEW_DIRECTORY` with a path that does not exist.
Compare the new survey codes, notes, breaks and coverage before adopting any later edition.
