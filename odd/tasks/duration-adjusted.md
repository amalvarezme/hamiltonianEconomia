# Duration-adjusted data and synthetic reachability screen
Colombia-first duration study with native-frequency observations. Branch feat/duration-adjusted-panel. Local only, ask-on-risk. Forecast ~350–500 authored lines plus generated data; unittest/CSV checks.
## Specs
S1. “implementa y crea carpeta con los dataset ajustados.” Separate real observations from synthetic records, preserve originals. Include all mapped countries with explicit availability/provenance; never fill unsupported cells.
S2. “lueto lanza las peiebas sinteticas y verifica hipotesis, aseguratw de que los toysets sean consistentes con las hipotesis de novedad y las caracterisitcas de los datos reales para que podamos armonizar el discurso”. Freeze the synthetic design, compare coverage/width and two clocks with matched measurement, and disclose what cannot be claimed.
## Tasks
T1 S1 parallel curation: Colombia dual clocks, Pacific replicas and European native-frequency aggregates on disjoint surfaces; complete: 9 countries, 2562 numeric cells. Commit cc3c985.
T2 S2 inline: separate search-duration cohort toy, reachability bounds and independent checks; complete: freeze 4b29e9c, independent CSV rescore and LP readback passed.
T3 S1,S2 inline: integrate reports and reproduce the results; verified: 81 score rows, real coverage and limits in REPORT.md.
## Log
L1: implementa y crea carpeta con los dataset ajustados. lueto lanza las peiebas sinteticas y verifica hipotesis, aseguratw de que los toysets sean consistentes con las hipotesis de novedad y las caracterisitcas de los datos reales para que podamos armonizar el discurso
L2: H-D1/3/4 pass on synthetic data; H-D2 fails on PER, BIH, MNE; no Colombian quarterly empirical conclusion. Missingness and alternate clocks are kept separate. Risk: none (additive research files; approved local public data fetches; no production contract or deployment changes). Native review flags subprocesses for PDF/LP commands; outside review is separate.
