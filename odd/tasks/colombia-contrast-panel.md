# Colombia contrast panel | harmonized disaggregated labor data and plausibility re-run

Objective: build a harmonized panel for Colombia and six contrast countries with demographic, education, duration and vacancy variables, then re-explore plausibility with the pending v04 items.
Branch `feat/colombia-contrast-panel`; delivery `ask-on-risk`; tests with `python3 -m unittest` inside the dataset folder.

## Specs

- **S1 — Countries and frequency.** User: "si, construye el dataset con los 7 paises". The seven are Colombia (focal), Chile, Uruguay and Dominican Republic (monthly), Serbia, Montenegro and North Macedonia (quarterly), as proposed on 2026-12-14. Monthly countries also carry quarterly series.
- **S2 — Variable types.** User (2026-12-14): "variables demograficas (edad, genero, etc) de educacion (nivel de formacion etc) y de vacancia (tiempo buscando empleo, areas de busqueda)". Carry unemployment by sex and age, by education level, by unemployment duration, labour-force denominators, informality and underutilization where published, and vacancies where a native source exists. Area or occupation sought is reported as unavailable unless a native series is found.
- **S3 — Native provenance only.** Every value traces to one raw source row with URL, retrieval date and checksum. No interpolation, frequency conversion or splicing. Break flags from the source are kept. The derived monthly panel in `datasets/labor-panel-pa-balkans/` is not used.
- **S4 — Colombia checks.** Verify whether ILOSTAT monthly Colombia is a single-month or moving-quarter estimate, explain the OECD 2019 discrepancy (10.88 vs 10.37) if possible, and record what the GEIH microdata adds (search method, occupation sought, sampling error). Report unresolved items as pending, never as resolved.
- **S5 — Plausibility re-run.** User: "luego vuelve a epxlorar la idea plausabiity segun lo que tenemos pendiente y estos datasets ajustados". Pending items come from `odd/tasks/unemployment-v04-plan.md` (selective explanations decision, review findings) and the v04 extension (groups and duration as port-Hamiltonian structure). The existing `sota-pool/` must not be destroyed: r08 citations depend on it.

## Tasks

| ID | Specs | Route | Status | Evidence |
| --- | --- | --- | --- | --- |
| T1 | S1-S3 | inline | done | RED import error, then 10/10 tests green; 278,020 rows from 19 snapshots |
| T2 | S4 | inline | partial | monthly is single-month (verified); OECD gap cause unconfirmed; GEIH variables pending |
| T3 | S2 vacancies | inline | partial | MKD JVS in panel; Chile IALI blocked by bot protection; Serbia NSZ PDF only; others not found |
| T4 | S5 | inline + plausibility agents | open | |

## Log

- **L1 (2026-12-14, user):** "si, construye el dataset con los 7 paises luego vuelve a epxlorar la idea plausabiity segun lo que tenemos pendiente y estos datasets ajustados"
- **L2 (2026-12-14, context):** Earlier requests in the session: "explora con el plan actual, como podemos mejorar la propuesta, preservando la idea de usar hamiltonianos para regularizar el modelo deep lesrning y favorecer la knterpretabilidad en prediccion de desempleo, y mira si podemos incluir variables demograficas (edad, genero, etc) de educacion (nivel de formacion etc) y de vacancia (tiempo buscando empleo, areas de busqueda)..."; "debemos dejar a colombia como pais de interes, y mira con que otros paises podriamos contrastarlo desde los patrones de desempleo, con los tipos de variables de interes."
- **L3 (2026-12-14, evidence):** Source screen. ILOSTAT rplumber API gives native monthly sex/age/education/duration for COL 2001-2026, CHL 2010-2026, URY 2012-2026, DOM 2015-2026; quarterly for SRB, MNE; MKD duration via Eurostat `lfsq_ugad`. Vacancies: MKD Eurostat `jvs_q_nace2`, Chile BCCh IALI, Serbia NSZ PDF bulletins; none for URY, DOM, MNE. Route: all inline (one sequential data unit, no writer trigger).
- **L4 (2026-12-14, evidence):** Built `datasets/colombia-contrast-panel/` (ILOSTAT 14 snapshots, Eurostat 5; 2.2 MB gzipped raw). Fail-closed code maps caught mixed ILOSTAT education schemes, so only `EDU_AGGREGATE` is requested. Colombia monthly gaps kept: duration and education March-May 2020, informality March-July 2020. `python3 -m unittest test_build`: 10 tests OK. Rebuild is byte-identical.
- **L5 (2026-12-14, evidence):** S4. ILOSTAT COL quarter equals mean of its months (max gap 0.005, 2014-2019) and monthly changes have lag-1 autocorrelation -0.07, so monthly values are single-month estimates. 2019: ILOSTAT 15+ 10.29, OECD IALFS 10.37, OECD LFS 15-74 10.95; cause not confirmed (likely population weights). GEIH microdata variable names not verified (DANE catalog not read this session).
- **L6 (2026-12-14, evidence):** S2 vacancies. Chile IALI page returns an Incapsula bot challenge; not bypassed. Pending a manual download or BCCh API credentials (user decision).
