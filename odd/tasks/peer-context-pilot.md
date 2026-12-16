# Second peer pilot: calendar, country and economic information
Standalone extension of 6c0d24c on feat/peer-context-pilot. Local only, ask-on-risk, ~900 authored lines. No changes to the first pilot or managed r12/v03.
Runner from root: implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/peer-context-pilot

## Specs
S1. “un segundo piloto que aísle el aporte de la estacionalidad, la heterogeneidad nacional y las variables económicas antes de introducir la estructura Hamiltoniana.” Identify incremental signals on a fixed grid; no Hamiltonian. Explicit approval for public official statistical sources without credentials carries over; no remote compute or publishing.
S2. “Estacionalidad del trimestre.” “Identificación y características del país.” “Variables macroeconómicas.” “Educación y vacantes verificadas.” Verify coverage and definitions, report exclusions rather than fill unsupported series. Separate missing data effects.
S3. “si” to the second pilot. Preserve first-pilot countries, windows, paired seeds, controls, loss variants and validation rule; produce reproducible comparisons. Retrospective only.

## Tasks
- T1 S1/S2 delegated complete cc1fee2: public macro series, validation, docs. Parallel with T2 across independent new surfaces, both substantial.
- T2 S1/S2 delegated complete 020d9b0: harmonized education and vacancy evidence, checks, docs.
- T3 S1/S2/S3 inline complete 52bec34: matched context adapter, features, ablations and configuration (parent owns shared seam).
- T4 S3 inline complete 4cbdd63: local probe, run, results and replay checks.

## Log
L1. “si” to “¿Avanzamos con ese segundo piloto?” following “Mi recomendación es realizar un segundo piloto que aísle el aporte de la estacionalidad, la heterogeneidad nacional y las variables económicas antes de introducir la estructura Hamiltoniana.”
L2. Assumptions: same 19 economies as datasets/peer-coherence-pilot/panel.py, same core raw data, B0–B4 and C0–C3. Quarterly context tables keyed country,period (e.g. COL,2020Q1); missing empty, no interpolation. Parent lags economic inputs one quarter or more and preserves each original target date. Primary h=1, h=4 secondary, no inference on independent seeds.
L3. T1–3 RED missing modules then GREEN 3 macro + 3 labour + 4 context tests. Parent rechecked source replay; offline CSVs matched. 302 + 194 + 284 authored lines. Cohort: CPI, FX, industry, education pass the training coverage floor. Vacancies only 2 countries, policy rates not verified. Additional sensitivity removes Australian industrial observations because of source extremes. Risk: none (new isolated pilot). RDD disabled globally; joint writer diff assessed medium under_budget after excluding unrelated inventory.
L4. T4 RED missing runner, comparison and curves function; GREEN 15/15, 4 temporary replay checks with seed 801 (QIE and QI_masks), original base rows identical. Probe estimated 214–321 serial seconds. Initial shell launcher stopped on a read-only shell variable before any result; confirmed no process or output before starting independent local shards. 840 fits, 138,320 forecasts, ~259 summed compute seconds. Source hashes, git checks and README links verified; first pilot untouched. Risk: none, standalone empirical scripts. RDD off. 4cbdd63 +405 authored lines, 1,185 total before this log.
L5. At h=1 C3 QIE improves mean MAE slightly for GRU and Transformer but remains behind B2/B3. At h=4 both worsen. Economic values vs masks alone have mixed signs. Only 8/5 quarters; no confirmatory claims. No new managed proposal, training on remote services or publication.
