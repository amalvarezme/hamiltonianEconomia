# International labour transition matrices and Latin American feasibility
Branch feat/international-labour-flows from daf4bfa; ask-on-risk, ~1,050 authored lines. Standalone data release, not a forecasting run.
Runner: python3 -B -m unittest discover -s datasets/international-labour-flows

## Specs
S1. “si” to “investiguemos y construyamos un dataset internacional específico de matrices de transición laboral entre empleo, desempleo e inactividad, incluyendo los países europeos de Eurostat y las economías adicionales que publiquen estos flujos”. Use anonymous, official, public aggregate releases. Check source, measurement units, nine cells, missingness and quality flags. Do not infer matched flows from stocks.
S2. “y explora que podemos hacer con paises latinoamericanos y colombia” — distinguish actual published matrices, surveys with linkage potential and other evidence. Colombia included, not a privileged reference country. No microdata downloads or personal identifiers.

## Tasks
- T1 S1 inline complete 043a265: shared schema, Eurostat and matrix eligibility, country summaries, QA.
- T2 S1 delegated complete 6045a7c: independent US official CPS time series adapter, checks and docs.
- T3 S1/S2 delegated complete b2efba9: independent Latin American published data adapter, checks and source documentation if available.
- T4 S1/S2 inline complete 76a0420 + 79bd56c: integrate, audit economic limits, Latin America and Colombia assessment, final validation.

## Log
L1. si, y explora que podemos hacer con paises latinoamericanos y colombia
L2. Public statistics only, no credentials or remote compute. Parallel writers T2/T3 each require substantial independent provider-specific extraction and verification on disjoint paths. Parent owns shared transforms, Git and integration. Monthly, rolling and calendar quarter clocks are not interchangeable; keep separate sample populations and methods.
L3. Europe RED missing source and table modules, GREEN five tests including 989 prior-cell overlaps, missing vs zero, orientation and Serbia kappa. 35 national geographies, 1,842 strict quarterly matrices. 240 authored lines, 043a265, RDD disabled. Risk: none (isolated new files).
L4. T2–3 observed RED, then 2+2 tests passed incl parent replay. US 439 unflagged matrices, Uruguay 56 complete matrices (14+, January 2022 to October 2026, two gaps). No splicing. +160 and +125 authored lines. RDD global off, committed range assessment medium under_budget. Risk: none (isolated adapters).
L5. Extracted 422 Australian monthly tables from current-weight GM1 with 46 verified overlapping months. Table 2 of BanRep BE1120 supports nine overlapping historic Colombian annual stratifications, not quarterly observations. BCCR ECE 2015-Q3 supplies one actual quarterly matrix. Initial second PDF fetch returned HTML; used the original verified PDF text and 144-share extract with the original digest. No microdata.
L6. RED missing regional builder, then green; RED Australian module and integration count then green. 14/14 offline tests, source hashes, 144 Colombian shares, local links, all row sums and unique country-period keys verified. 2,760 strictly eligible tables in 38 countries and nine separate Colombian historic rows. Authored lines +116 and +275 (916 total before log); generated files excluded. RDD off; risk none (new local aggregate data products only).
