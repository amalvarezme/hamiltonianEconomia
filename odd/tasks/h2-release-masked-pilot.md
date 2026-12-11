# H2 synthetic forecast bridge
Objective: implement a separate local forecasting pilot, preserve H3 and delimit the real-data claims.
Branch: feat/h2-release-masked-pilot; ask-on-risk, local only; ~300 authored lines; unittest and deterministic CLI.
## Specs
S1. “implementa tu plan”: forecast unemployment from released inputs, compare matched accounting / generic / Hamiltonian arms and a flow reference; retain negative controls.
S2. “para luego probar en los datos reales disponibles”: give a reproducible eligibility check and a route for H1 and H2, not a pooled real-data claim.
## Tasks
T1 [S1] inline: independent local release-mask experiment and protocol, freeze before scoring. Complete: ce11217, four deterministic tests passed.
T2 [S1,S2] inline: run frozen comparison; report regime results, real-data checks and limits. Complete: result commit following ce11217; independent CSV rescore and byte-identical replay passed.
## Log
L1: implementa tu plan
L2: Current managed r02 already declares H2 primary. No managed experimental revision exists; local exploratory research pilot only, no empirical validation, no publication.
L3: Under-budget assessment for the frozen pilot. Test criterion not met; real input columns numerically redundant. Full results and local display pins available. Risk: none (new local research scripts and passive outputs; no deploy or shared API change).
