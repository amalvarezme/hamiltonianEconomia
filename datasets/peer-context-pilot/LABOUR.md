# Verified quarterly labour covariates

`labour.csv` contains the same 1,767 country–quarter keys as the first pilot,
limited to 1976Q1–2025Q4. Its periods are economic reference quarters, **not**
publication dates. Blank means unavailable or excluded; nothing was interpolated,
forward-filled, or replaced by another series. These are current-vintage values
for retrospective analysis, not a real-time reconstruction.

## Education

`advanced_pct` is 100 × the labour force aged 25+ with advanced education
(`EDU_AGGREGATE_ADV`, ISCED 2011 levels 5–8) ÷ the total labour force aged 25+.
Both ILOSTAT inputs are quarterly headcounts in thousands, both sexes, and are
matched on country, reference quarter and the exact first-pilot survey. The
denominator includes all education levels, not just recorded advanced/basic/etc.
It is not the tertiary share of the overall population or the employment rate
of the tertiary-educated. See
[ILOSTAT's education classification](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/).

A blank or flagged stock, a nonpositive denominator, and a survey-break quarter
leave the ratio blank. The snapshot contains 41 breaks across the two ILOSTAT
inputs; the builder also respects first-pilot survey breaks. A zero numerator
with a positive denominator is an observed zero. Calculated shares are rounded
to six decimal places. The audit prints the source break quarters.

## Vacancies

`vacancy_pct` is Eurostat's unadjusted quarterly job vacancy rate (`JVR`) for
all establishment size classes in NACE Rev. 2 B–S, from `jvs_q_nace2`.
The denominator is vacant plus occupied posts; this is a stock rate, **not**
a count of online job advertisements. See the
[Eurostat series](https://ec.europa.eu/eurostat/databrowser/view/tps00172/default/table?lang=en)
and [job vacancy metadata](https://ec.europa.eu/eurostat/cache/metadata/en/jvs_esms.htm).

Only the five European panel geographies were requested (FRA, GBR, MKD, MNE,
SRB). The response contains no MNE or SRB series. All 58 French source values
have Eurostat's `d` (definition differs) flag, consistent with the metadata's
incomplete public-institution coverage; they remain in the frozen raw response
and are not transferred to the comparable CSV column. Missing, confidential,
unreliable and break-flagged observations are not used. The one provisional
UK observation retains its reported value and is flagged in the audit.
The UK series ends before either validation split. With the economic lag of one
quarter before the feature origin, only MKD has any verified values among
validation or test windows at either horizon. Retain the series for separate
analysis; this coverage does not support interpreting a common-grid vacancy
ablation as a cross-country comparison.

## Coverage

Counts are nonblank observations on the panel. Endpoints are not evidence
that the entire intervening range is available.

| Country | Panel quarters | Education, first–last | JVR, first–last |
|---|---:|---|---|
| AUS | 191 | 31 (2018Q2–2025Q4) | 0 |
| BRA | 56 | 55 (2012Q2–2025Q4) | 0 |
| CAN | 200 | 144 (1990Q1–2025Q4) | 0 |
| CHL | 64 | 61 (2010Q2–2025Q4) | 0 |
| COL | 76 | 71 (2007Q2–2025Q4) | 0 |
| CRI | 62 | 61 (2010Q4–2025Q4) | 0 |
| DOM | 44 | 42 (2015Q2–2025Q4) | 0 |
| FRA | 112 | 101 (1993Q1–2025Q4) | 0 |
| GBR | 133 | 131 (1992Q3–2025Q4) | 77 (2001Q2–2020Q3) |
| KOR | 104 | 103 (2000Q1–2025Q4) | 0 |
| LKA | 78 | 57 (2010Q2–2025Q4) | 0 |
| MEX | 108 | 99 (1996Q2–2025Q4) | 0 |
| MKD | 84 | 78 (2005Q1–2025Q4) | 56 (2012Q1–2025Q4) |
| MNE | 64 | 58 (2011Q1–2025Q4) | 0 |
| MNG | 64 | 62 (2010Q2–2025Q4) | 0 |
| PHL | 99 | 27 (2016Q2–2025Q4) | 0 |
| SRB | 60 | 57 (2008Q4–2025Q4) | 0 |
| THA | 56 | 55 (2010Q2–2025Q4) | 0 |
| URY | 112 | 101 (1998Q2–2025Q4) | 0 |
| **Total** | **1,767** | **1,394** | **133** |

## Replay and source attribution

The [manifest](labour_raw/manifest.json) records the three official HTTPS
requests, UTC acquisition times and SHA-256 hashes of the **uncompressed**
response bodies. Requests used anonymous GET with `User-Agent: research-client`;
the responses are frozen without changing their content. No refresh is needed
to rebuild the CSV, and no external service is used at replay time. From the
repository root:

```bash
PY=implementations/peer-coherence-pilot/.venv/bin/python
"$PY" -B datasets/peer-context-pilot/labour.py | cmp - datasets/peer-context-pilot/labour.csv
"$PY" -B datasets/peer-context-pilot/labour.py --audit
"$PY" -B -m unittest discover -s datasets/peer-context-pilot -p test_labour.py -v
```

Sources: International Labour Organization, ILOSTAT database, country survey
tabulations, `EAP_TEAP_SEX_AGE_EDU_NB_Q` and `EAP_TEAP_SEX_AGE_NB_Q`
([ILOSTAT attribution](https://ilostat.ilo.org/about/dissemination-and-analysis/),
[ILO rights and permissions](https://www.ilo.org/rights-and-permissions));
Eurostat, `jvs_q_nace2`
([reuse policy](https://ec.europa.eu/eurostat/help/copyright-notice)).
The panel filter and education ratio are this pilot's transformations.
