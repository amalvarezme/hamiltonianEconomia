# Colombia GEIH: four monthly snapshots of the two-clock gap

**Observed data, descriptive audit.** January, April, July and October 2024 are separate monthly cross-sections, not quarterly averages or individual transitions. Each estimate uses the same within-month universe: unemployed people aged 15–74 with qualifying prior work (P7430=1), weighted by FEX_C18. The gap is the percentage-point increase in classification as long-search when using search time alone rather than the shorter of search time and time since last qualifying employment.

| Reference month | Added percentage points at >=52 weeks | Added percentage points at >52 weeks |
|---|---:|---:|
| January 2024 | 1.21–1.70 | 0.61–1.41 |
| April 2024 | 1.76–2.38 | 1.16–2.17 |
| July 2024 | 1.25–2.13 | 0.80–2.32 |
| October 2024 | 1.50–2.13 | 0.52–1.42 |

With the same definition and treatment of ambiguous answers, the gap's lower bound is positive in **all four months** at both thresholds. The size varies: under the inclusive threshold April's lower bound exceeds January's upper bound in the reported weighted data. That is **not** evidence of a statistically significant month-to-month change: these are logical bounds conditional on measurement and missingness, not confidence intervals and not adjusted for sampling variance, seasonality or the survey design. Under the strict threshold the January and April ranges overlap. We cannot infer individual search transitions, persistence dynamics or a predictive advantage of the Hamiltonian. A forecasting study needs consecutive native monthly observations, verified publication timing, independently supported transition bounds and held-out targets. Do not interpolate the missing months.

## Provenance and verification
Only Characteristics and Non-employed CSV modules were read from the four user-downloaded [GEIH 2024 packages](https://microdatos.dane.gov.co/index.php/catalog/819/get-microdata). April stores the CSVs in an inner ZIP; the other archives have CSVs directly. Month and year are checked in both modules; no records were extracted. P7250 998/999 was treated as unknown, and months-to-weeks uncertainty was propagated as in [the intake method](../MARCO2018.md). No person-level records were stored or published.

Weights for the unrestricted national DSI=1 marginal match the official workbook values to within **0.001 person in all four months** (sheet `Total nacional`, values in thousands converted to persons). This reconciles national coverage, not the validity of duration reports.

| Month | National weighted persons (rounded) | Official annex cell |
|---|---:|---|
| Jan | 3,192,955 | [Jan annex](https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-ene2024.xlsx) JR27 |
| Apr | 2,724,391 | [Apr annex](https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-abr2024.xlsx) JU27 |
| Jul | 2,554,683 | [Jul annex](https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-jul2024.xlsx) JX27 |
| Oct | 2,351,446 | [Oct annex](https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-oct2024.xlsx) KA27 |

Archive SHA-256 in month order:
- January: `cb57a0fa869b8e05505273433814fa7014c709a0fd2d444024c0418b5785c97a`
- April: `97ac28428772daf9f2b12783291225ac3c2ce16ccf03cb1d491aa730ae6990f6`
- July: `05d3631b68af0f46ded19c76c96106490bb73a2e3358790f18ab8b8381a6f96b`
- October: `158907f552fdc805750d1fa1704c14133d4db7220939d32cb6d2112e8b7aeed5`

[Exact weighted output](clock-gap.csv). Verified byte-identical rerun with reversed input order and January equal to [the frozen first pilot](../jan-2024-pilot/clock-gap.csv). To replay from the parent directory:

```sh
python3 -B geih_batch.py \
  --month 2024-01 "$HOME/Downloads/Ene_2024.zip" \
  --month 2024-04 "$HOME/Downloads/Abril 2024.zip" \
  --month 2024-07 "$HOME/Downloads/Julio_2024.zip" \
  --month 2024-10 "$HOME/Downloads/Octubre_2024.zip" \
  --output /tmp/new-geih-2024-gaps.csv
```
