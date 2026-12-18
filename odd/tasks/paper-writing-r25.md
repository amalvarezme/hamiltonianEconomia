# Feature: Phase 8 manuscript drafting for r25/v05
Objective: write the 55 blocks of paper/main.tex from proposal r25, protocol v05 and the single held-out run, through paper_cli (redactor, write --precheck, contract-auditor, section-grounding-auditor). Branch feat/ia-hln-v5 (paper/ is gitignored: main.tex is not committed). Delivery: ask-on-risk. Runner: paper_cli verbs.

## Specs
- S1 (L1) "si, pasa a la redacción de la fase 8".
- S2 The paper describes only the final, approved experiments, models and results (r25, v05, Unemployment-Forecast-Heldout); never rounds, pilots, the proof of concept or superseded revisions (workspace CLAUDE.md, Phase 8).
- S3 Structure decided by the operator 2026-12-18: related work "Sí, sección propia (Recommended)"; dataset "Experimental Setup (Recommended)".
- S4 Back matter: authorship, funding, data and code, ethics recorded as declarations; no conflicts of interest; AI-use declaration with papersmith and its arXiv link (texts in paper/working-notes/back-matter-decisions.md).
- S5 Every claim has a source that holds it; refs.bib only from `bib build`; `resolve --references` after citations change.
- S7 (L3) Related Work: "paea el related work no uses subtitulos o subsecciones, mira como lo hemos trabajado en itros papers en engram conectando apropiadamente los parrafos". No \subsection; one block of 2-3 paragraphs per family; each block opens with a sentence naming the family and bridging from the previous one; each paragraph closes on a cited limitation (pattern of smithPaperArxiv and viewsJennyPaper).
- S6 AUDIT_EXHAUSTED on a block stops that block and goes to the operator.

## Tasks
- T1 (S1-S3) skeleton with frame, mark revisions (proposals r, experiments v), mark reference-papers evidence — done (inline)
- T2 (S1, S2) observe and declare facts (insumos-observer), bind formulation and experimental-design sections — done (dataset bound to the ILO quick guide, guidance/data-sources, classed evidence)
- T3 (S5) section citation folders guidance/<section>/ with ingested cited papers (from .papersmith/citations.json and the SOTA pool) — pending
- T4 (S4) back-matter blocks — 6 of 7 written (author contributions, funding, data, code, ethics, conflicts); AI-use declaration waits for the papersmith citation (T3)
- T5 (S1-S2, S5-S6) waves 1-9 of the body, title, keywords and abstract — pending
- T6 verify, compile, figures (G3, G4) — pending

## Log
- L1 (2026-12-18) Operator: "si, pasa a la redacción de la fase 8".
- L2 (2026-12-18) skeleton --related-work yes --dataset-in experimental-setup --frame opened 55 blocks; proposals and experiments revision rules marked; guidance/reference-papers classed evidence (10 ingested papers). Blockers seen: facts dataset, experimental-design, results, formulation, implementation, skeleton; bindings for formulation and experimental-design; every body section lacks guidance/<section>/.
- L3 (2026-12-18) Operator: "paea el related work no uses subtitulos o subsecciones, mira como lo hemos trabajado en itros papers en engram conectando apropiadamente los parrafos". Engram #4481 (smithpaperarxiv) and viewsJennyPaper: no subsection titles, bridged family blocks. The contract disqualifier 'lacking its dedicated subsection' stays; viewsJennyPaper's judge cleared it with the same layout; if it fires here, escalate.
- L4 (2026-12-18) insumos-observer report validated (observe ok: formulation, dataset, experimental-design, implementation, results); five facts declared. separate settled at round 2 (proposal r25) and round 1 (protocol v05); bindings recorded for mm-borrowed-machinery, mm-proposal, es-assessment, lim-validation-items, block-5 (share), slot-5 (share). Open: dataset binding needs an ingested evidence paper; citation folders guidance/<section>/; keyword-bounds and classification-line declarations; skeleton fact for block-6.
- L5 (2026-12-18) Operator: "Sí, ILOSTAT y Eurostat (Recommended)" for ingesting the public metadata. ilostat.ilo.org refused every request (Cloudflare 403); ingested instead the ILO quick guide on interpreting the unemployment rate (www.ilo.org wcms_675155.pdf) plus the UNE_DEAP_SEX_AGE_RT_Q metadata row, and the Eurostat lfsi_long ESMS (HTML printed to PDF locally). Chart labels the extractor read as headings were demoted to text in the ILO .md (word count unchanged). dataset bound: es-dataset claims the guide; block-1 and slot-1 share.
- L6 (2026-12-18) Back matter written through redactor, precheck and contract-auditor: conflicts, ethics, funding, code availability (both repos with commits, checked through the GitHub API), data availability (tree URL pinned to ec84d46 because datasets/mixed-panel is not on main), author contributions. Undecidable verdicts (non-blocking): author contributions, role confirmation by the co-authors; data availability, whether the data folder alone reproduces the numbers. Preamble owes \usepackage[spanish,english]{babel} for the Spanish grant title.
