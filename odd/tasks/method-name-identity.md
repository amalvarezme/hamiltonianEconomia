# Method name identity (PSANH)

Objective: papersmith makes the proposal's name and acronym consistent from its methods definition onward (text, tables, figures, results and discussion, conclusions); this paper uses PSANH that way. Branch: main (workspace), feat/method-name-identity (papersmith). Delivery: ask-on-risk. Runner: uv run --frozen python -m pytest (papersmith).

## Specs

- S1. Verbatim: "ajusta smith oara que cuando se defina la sigla o nombre del metodo sea consistente su uso y declaracion despues de explixarla y definarla en mos metodos. para que se use en tablas, figuras y discusiones y resultados y discusiones, dandole identidad a los papers." papersmith: the methods define the proposal's full name and acronym explicitly; afterwards every reference uses the acronym (no generic noun, no second expansion), including table rows, figure labels and captions, results and discussion, and conclusions. Enforced by a write-time refusal for the mechanical cases, contract disqualifiers judged by the contract auditor, and an advisory verify check.
- S2. Verbatim: "ajusta smith, comit merge push release, actualiza en local y en oroyectos". Release 0.92.12, pipx install, smith upgrade of the 14 workspaces.
- S3. Verbatim: "ajusta este paper con ese cambio". The methods define "pooled seasonal autoregressive--neural hybrid (PSANH)" explicitly; every later reference to the trained proposal uses PSANH in text, tables and figures. Component names declared as contributions (e.g. "pooled hybrid forecaster") stay as names of components. es-assessment stays unwritten (operator decision).

## Tasks

- T1 [S1] papersmith method-name rule — route: delegated (papersmith repo, parallel with T3) — status: done (c33fabec, merge a138d99c)
- T2 [S2] release 0.92.12, install, upgrade — route: inline — status: done (v0.92.12, 14 workspaces upgraded)
- T3 [S3] rewrite blocks and relabel tables/figures — route: inline — status: done (19 blocks written, 4 figures replaced)
- T4 [S3] compile, verify, commit — route: inline — status: done (see workspace commit)

## Log

- L1 (2026-12-19) Operator: "le diste el nombre de PSANH a la propuesta. sin embargo no usas dicha definucion despues de explixarla o incluso no la declaras explixitamebte en metodos. ademas en resultados y discusion ni en conclsiones, o figuras descriptivas, tablas o figuras de resultados la usas. ajusta smith oara que cuando se defina la sigla o nombre del metodo sea consistente su uso y declaracion despues de explixarla y definarla en mos metodos. para que se use en tablas, figuras y discusiones y resultados y discusiones, dandole identidad a los papers. ajusta smith, comit merge push release, actualiza en local y en oroyectos y ajusta este paper con ese cambio"
- L2 (2026-12-19) Survey: PSANH appears only in the abstract and introduction; about 17 blocks name the proposal "the hybrid", "the full forecaster" or "the proposed forecaster". Contracts already say "The method has one name ... then the proposed followed by the acronym" with nothing enforcing it.
- L3 (2026-12-19) Applying the rule found STRUCTURAL_CARRIES_CLAIM "named external object 'PSANH'" for mm-preamble and rw-closing; the writer extended type_structural with own_names (proposal acronym and full-name words). Released in 0.92.12 (https://github.com/LIAUNAL/papersmith-ai/releases/tag/v0.92.12).
- L4 (2026-12-19) Paper: methods define "pooled seasonal autoregressive--neural hybrid (PSANH)" in mm-proposal ("The proposed PSANH forecaster" subsection); 19 blocks renamed and written with every judge clear (mm-proposal grounding 53 supported, 3 undecidable); MAE table row, figures rd-examples, rd-contrasts, rd-ablation and rd-timing label PSANH. Compile 41 pages, 0 overfull, 0 undefined; verify ok, method-name pass. Component names ("Pooled hybrid forecaster for accuracy by horizon") kept as declared contributions.
