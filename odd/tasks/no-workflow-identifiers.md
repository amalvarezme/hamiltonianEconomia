# No workflow identifiers in the manuscript

Objective: the manuscript never names papersmith's workflow identifiers (hypothesis, pillar, experiment, problem or objective codes such as H11); papersmith refuses them when a block is written and reports them in verify. Branch: main (papersmith: feature branch, then release). Delivery: single release 0.92.11. Runner: pytest (papersmith, `uv run --frozen python -m pytest`).

## Specs

- S1. Verbatim: "no podemos incluir siglas de hipotesis, pilares, provlemas, onjetivos, etc en el manuscrito. por ejemplo H11 etc. debe ser claro para el lector la redaccion sin necesidad de conocer flujos o notacin de papersmith."
- S2. Verbatim: "ajusta papersmith, comit push release, actualiza local y proyecto". papersmith refuses a block draft whose prose carries a workflow identifier (`write --precheck`, `write`, `humanize --apply`), reports the whole manuscript in `verify`, and the redactor and the skill state the rule; released, installed locally, workspaces upgraded.
- S3. Verbatim: "regenra el escrito evitando ese tipo de redaccion". Every block of paper/main.tex that names such an identifier is rewritten in plain words through the block shuttle (precheck, contract judge, write), and the figures carry none (Fig. rd-lenses labels).
- S4. Verbatim: "no hablar de hipotesis inconclusas o no soportadas en conclusiones o discusion, hablar de los conceptos y de los resultados obtenidos, resaltando lo novedoso y el contraste contra el estafo del arte, y dejando las limitantes solo para la secciones limitaciones". papersmith refuses a results-and-discussion or conclusions draft that states a hypothesis verdict, and those contracts say to report concepts and results, highlight the novelty against the state of the art, and keep limitations in the limitations block; released with S2.
- S5. The manuscript's results-and-discussion and conclusions blocks are rewritten that way.

## Tasks

- T1 [S2] papersmith rule, tests, docs — route: delegated (parallel unit, disjoint surface: papersmith repo) — status: done, commit 426a46b7 (3723 passed, harness clean)
- T2 [S2] release 0.92.11, install, upgrade workspaces — route: inline — status: done (tag v0.92.11, merge e3083177, 14 workspaces upgraded)
- T3 [S3] rewrite blocks es-training-details, rd-contribution-blocks, rd-general-task, bm-code-availability; redraw rd-lenses labels — route: inline — status: done (judges: 36 clear + 1 undecidable, 38, 38, 20 clear; PDF text has 0 identifiers)
- T5 [S4] papersmith verdict rule and contract bullets — route: delegated (papersmith repo, parallel with T6) — status: done, commit d0970f90 (148 focused tests passed; 2 pre-existing failures in test_section_house_style venue templates also fail on the base)
- T6 [S5] rewrite rd-general-task, rd-contribution-blocks, concl-block-2, lim-validation-items — route: inline — status: done (38, 38 (+1 undecidable), 16, 13 clear; PDF 41 pages, 0 verdict sentences)
- T4 [S3] compile, verify (new check passes), commit, Pages on request — route: inline — status: done (verify ok, workflow-identifiers pass, verdict scan clean; Pages published at operator request)

## Log

- L1 (2026-12-19) Operator: "revisa la redaccion y los contratos y reglas de smith. no podemos incluir siglas de hipotesis, pilares, provlemas, onjetivos, etc en el manuscrito. por ejemplo H11 etc. debe ser claro para el lector la redaccion sin necesidad de conocer flujos o notacin de papersmith. ajusta papersmith, comit push release, actualiza local y proyecto y regenra el escrito evitando ese tipo de redaccion"
- L2 (2026-12-19) Survey: 34 identifier tokens in 6 blocks (H8-H14, E14), and H11/H14 labels inside Figures/rd-lenses.pdf. papersmith has only the advisory caption-identifiers check (captions only); the hard rule goes into paper_write._stage_prose_checks.
- L3 (2026-12-19) Names used: accuracy hypothesis (H8), coverage hypothesis (H13), seasonal-start (H9) and profile-stability (H12) hypotheses, phase-plane hypothesis (H10), cycle-error reading (H11), flow-attribution reading (H14), exact Shapley attribution (E14). es-dataset and mm-proposal hits were calendar quarters (Q1, Q4), not identifiers. repository-url declaration re-recorded with the same wording minus "E14 and H12". Fig. rd-lenses labels now "Cycle error, ..." and "Flow attribution, ...". Judge on es-training-details left one undecidable bullet (coverage vs calibration naming); kept "coverage hypothesis". Compile 41 pages, 0 overfull, 0 undefined.
- L4 (2026-12-19) Operator: "ajusta smith para evitar este tipp de redaccion ero. Its confirmatory
hypothesis, that it beats local linear, pooled ridge and pooled LSTNet comparators at the stated
horizons, was nevertheless inconclusive: , no hablar de hipotesis inconclusas o no soportadas en conclusiones o discusion, hablar de los conceptos y de los resultados obtenidos, resaltando lo novedoso y el contraste contra el estafo del arte, y dejando las limitantes solo para la secciones limitaciones"
- L5 (2026-12-19) T6: rd-general-task (38 clear after re-draft restoring two guards) and lim-validation-items (13 clear after folding the six-economy and development-data costs into the lenses item) written. concl-block-2 AUDIT_EXHAUSTED: the re-draft cleared the lens-readings and stand-alone issues but "Cycle-implied unemployment changes showed no association with the four-quarter held-out error" fires as overstatement; operator decides.
- L6 (2026-12-19) Operator on concl-block-2 AUDIT_EXHAUSTED: "Remove the sentence (Recommended)". Removed; judge 16/16 clear; written. rd-contribution-blocks leftover "verdict" sentence and tab:rd-planes caption reworded to "primary reading ... robustness checks" (38 clear). T5 delegated to a writer on feat/no-workflow-identifiers.
- L7 (2026-12-19) Operator: "publica github pages y pásame el link del pdf". Published gh-pages cf8cbc4aef2d; live snapshot/en/api/pdf.pdf byte-identical to paper/main.pdf. papersmith 0.92.11 released (https://github.com/LIAUNAL/papersmith-ai/releases/tag/v0.92.11), installed, 14 workspaces upgraded.
