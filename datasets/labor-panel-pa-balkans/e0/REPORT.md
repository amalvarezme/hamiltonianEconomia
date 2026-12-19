# E0 — Can the nine-country panel support r08?

**Decision: HOLD. No model fitting.** This local evidence bundle admits no
forecast origins. It does not establish that usable national series do not
exist. The panel is not a release archive; verified origin counts for a
future reconstruction are unknown, not zero. Neither a monthly nor a
quarterly nine-country performance claim is supported.

Scope: source and clock audit on 2026-12-12 (Bogotá) for
[r08](../../../proposals/research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r08.md),
using the draft [V4C admission rules](../V4C_DESIGN.md). The 2019–2024
candidate origins require 48 consecutive verified monthly targets or 16
consecutive quarterly targets, then at least 24 monthly or 8 quarterly
matched test origins per horizon. Even treating every documented check as
valid would not meet the history gate. No calibration, splitting, modeling
or remote publication occurred.

## Decision records

- [Inventory](inventory.csv): 45 country-variable combinations. Nonempty
  and consecutive grid counts are not native observations. Source IDs
  are leads, not assignments to historical rows.
- [Observation manifest](observations.csv): 52 evidence points, not a
  training set. These comprise 33 existing Mexican unemployment releases,
  eight further unemployment checks, nine January CPI checks and two FX
  checks. 49 have day-level release dates; 45 have source hashes, including
  existing bulletin hashes. Unknown metadata stay missing or unverified.
  No series gets a first-release label just because its web page has a date.
- [Exclusions](exclusions.csv): 540 decisions, one per country, variable,
  monthly/quarterly frequency, dated/retrospective track and horizon.
  The same three calendar horizons are expressed as 6/9/12 months or
  2/3/4 quarters. Repeated rows across horizons are decisions, not samples.
- [Origin manifest](origins.json): empty admission list, frozen source and
  output hashes. This is a fail-closed audit of a snapshot, not a generic
  mechanism to enroll a new series. All five legacy columns remain separate
  from the evidence points. Do not use the effective unemployment proxy.

## Critical source reconstruction finding

The [original notebook](../../../inputs/tesis-phd/notebooks/Verificacion_Objetivos_1_2_3_Tesis.ipynb)
uses `UNE_DEAP_SEX_AGE_MTS_RT` at lines 231–241 and tries to parse the
second classification as a month or quarter at lines 243–271. In the
[ILOSTAT catalogue](https://ilostat.ilo.org/data/), the sex-age-marital
status breakdown is annual or quarterly. The [bulk indicator index](https://rplumber.ilo.org/files/website/bulk/indicator.html)
lists `UNE_DEAP_SEX_AGE_MTS_RT_A` and `_Q`, not a monthly version of that
breakdown. The general unemployment series to inspect are
`UNE_DEAP_SEX_AGE_RT_M` and `UNE_DEAP_SEX_AGE_RT_Q`. Read time and
frequency from the native period and preserve the total-sex and compatible
age slice, survey source, universe and all flags. Do not use marital status
as a time field or silently choose a subgroup.

The original parser also expands quarterly reference periods into three
months and replaces equal-priority observations in response order
(lines 309–318). The IMF branch expands quarters too (lines 350–391).
The final export can fall back to IMF unemployment or a ratio of counts,
including a possible latent labor-force denominator (lines 575–606).
No winning-source ID, reference window or publication timestamp survives
per value. This is a demonstrated provenance defect, **not** proof that
every row comes from a particular marital-status subgroup. The target
column cannot be repaired by rounding or a date shift.

## Direct national checks

Rates in percent of the respective labor force. The table reports one
primary publication per country. For a quarterly publication the panel
column is the list of grid entries, not an estimate of the official
quarterly rate. Publication date is not the reference date.

| Country / source | Reference | Published | Official | Legacy grid | Interpretation |
|---|---|---|---:|---|---|
| [Colombia, DANE](https://www.dane.gov.co/files/operaciones/GEIH/cp-GEIH-ene2024.pdf) | Jan 2024 | 2024-02-29 | 12.7 | 11.9140 | National headline differs at published precision |
| [Mexico, INEGI](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2024/IOE/IOE2024_03.pdf) | Feb 2024 | 2024-03-27 | 2.5 | 2.4280 | National unadjusted first release differs |
| [Chile, INE](https://www.ine.gob.cl/sala-de-prensa/prensa/general/noticia/2025/01/31/la-tasa-de-desocupaci%C3%B3n-nacional-fue-8-1-en-el-trimestre-octubre-diciembre-de-2024) | Oct–Dec 2024 | 2025-01-31 | 8.1 | 8.5060 / 8.3740 / 8.3430 | Rolling quarter, not a December point |
| [Peru, INEI](https://www.inei.gob.pe/media/MenuRecursivo/noticias/nota-de-prensa-n-070-2024-inei.pdf) | 2024 Q1 | 2024-05-15 | 6.4 | 6.2680 / 6.1370 / 5.8250 | National EPEN quarter; do not substitute Lima |
| [Albania, INSTAT](https://www.instat.gov.al/media/13103/lfs-q4-2023-pressrelesase-anglisht.pdf) | 2023 Q4 | 2024-03-11 | 10.7 | 10.9260 × 3 | Published age 15+ |
| [Bosnia and Herzegovina, BHAS](https://bhas.gov.ba/data/Publikacije/Saopstenja/2024/LAB_00_2024_Q2_1_BS.pdf) | 2024 Q2 | 2024-09-11 | 13.3 | 10.8730 × 3 | Published age 15–74 |
| [North Macedonia, SSO](https://www.stat.gov.mk/pdf/2025/2.1.25.03_mk.pdf) | 2024 Q4 | 2025-03-07 | 11.9 | 11.7910 × 3 | Local-language title and body say Q4; English heading says Q3. Check table before admission |
| [Montenegro, MONSTAT](https://www.monstat.org/eng/novosti.php?id=3899) | 2023 Q4 | 2024-03-19 | 12.2 | 13.1460 × 3 | Release reports 15–89; reconcile age scope |
| [Serbia, SORS](https://publikacije.stat.gov.rs/G2025/HtmlE/G20251056.html) | 2024 Q4 | 2025-02-28 | 8.6 | 7.4510 × 3 | Preliminary national results, 15+ |

[Colombian age definition](https://www.dane.gov.co/files/operaciones/GEIH/bol-GEIH-ene2024.pdf)
and [Chilean rolling-window description](https://www.ine.gob.cl/estadisticas-por-tema/mercado-laboral/ocupacion-y-desocupacion).
These checks are not harmonized measurements. A discrepancy does not
establish the cause (revision, survey universe, seasonal treatment, or
source selection). An apparent match does not prove series identity.

The [Mexican archive](../mexico-inegi-first-release-rates-2026-extension.json)
covers February 2024–October 2026 with publication lags of 22–34 calendar
days from month-end. Only 14 releases overlap nonempty legacy values;
12 agree at one decimal. The two exceptions are February 2024 and January
2025 (2.7 versus 2.6470). Do not splice. Even 15 more observations would
only bring the file to 48; the 2019–2024 backtest needs earlier vintages
and separate future targets. Newer releases cannot backfill older origins.

The local [European counts](../../duration-adjusted/europe/observed/observations.csv)
and [Pacific evidence](../../duration-adjusted/pacific/README.md)
are not substitute national rates. Numbers unemployed and shares among
unemployed have different denominators. Treat break flags in related data
as prompts for a series-specific review, not flags copied into another
series. In particular inspect the 2021 European break and survey redesigns
before bridging histories.

## Inputs

- **Inflation:** eight of nine January 2024 year-on-year figures agree at
  each agency's printed precision. Serbia is 6.4% versus 6.4771% on the
  grid. The [checks](official_checks.json) name the original national
  releases. A single correct month cannot establish timing for a history.
  The code can use the published rate or compute it from a CPI index.
- **FX:** the [BCRP PN01210PM period average](https://estadisticas.bcrp.gob.pe/estadisticas/series/mensuales/resultados/PN01210PM/html/2024-1/2024-8)
  gives 3.740 and 3.827 PEN/USD in January and February 2024 versus 3.7400
  and 3.8300. This is a precision check only. Do not mix a period average
  with the notebook's month-end fallback. [BIS XRU](https://data.bis.org/topics/XRU?m=232)
  is a candidate for a future consistent definition, not an enrolled source.
- **Policy rate:** only a documented policy instrument is eligible.
  The notebook accepts bill, deposit or lending rates as substitutes.
  An [official BCRP policy decision](https://www.bcrp.gob.pe/docs/Transparencia/Notas-Informativas/2024/nota-informativa-2024-01-11.pdf)
  is not itself a monthly average. Recover effective dates and aggregation.
- **Industrial production:** never pool adjusted with unadjusted series.
  Peru has no values in this export. Origin-month coverage in Colombia
  is 9/72. Exclude unavailable add-ons rather than filling with zero.

## Permissions and remaining evidence

The [Smith registry](../../registry.json) and [search record](../../search-2026-12-12.json)
are source-screening records, not authorization for training or redistribution.
The [ILO data terms](https://www.ilo.org/rights-and-permissions) cover qualifying
recent public aggregates. The [retrieval log](../../e0-ilostat/retrieval-2026-12-12.json)
records HTTP 403; there was no statistical payload or QC. Neither the
[Eurostat reuse terms](https://ec.europa.eu/eurostat/help/copyright-notice)
nor the [IMF terms](https://www.imf.org/en/About/copyright-and-terms)
were recognized by Smith's license classifier. No override was used.
These statuses are not adverse decisions by the providers. Candidate
catalogues: [Eurostat quarterly unemployment](https://ec.europa.eu/eurostat/databrowser/view/une_rt_q/default/table),
[IMF CPI](https://data.imf.org/en/datasets/IMF.STA%3ACPI) and
[IMF exchange rates](https://data.imf.org/en/datasets/IMF.STA%3AER).
Do not automate bulk extraction under unresolved terms.

Next, obtain current ILOSTAT M and Q exports with source and note
dictionaries. Reconcile national and age definitions, flags and adjustment;
keep a dated vintage track separate from the retrospective snapshot.
Recover source-verified inflation and period-average FX, their publication
calendars and permitted use. For each proposed origin, require complete
training history and released inputs before counting matched native targets.
Do not infer national publication dates from a database update date.
Check redistribution terms independently before exporting any derived file.

## Reproduction

From this directory run `python3 -B audit.py` to rebuild the four local
audit outputs from frozen evidence, then `python3 -B -m unittest test_audit`.
No network calls. Values from the existing INEGI archive retain their original
document hashes; other checks record a hash where article bytes could be
read. A missing hash is explicit, never replaced with a hash of the URL.
Comparisons use decimal half-up rounding at the publication's precision.
The original CSV, thesis notebook, proposal and experimental protocol
are not modified. No raw national documents are redistributed.
