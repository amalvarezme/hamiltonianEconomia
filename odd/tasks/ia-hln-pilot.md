# IA-HLN · integrated exploratory prototype
Local feat/ia-hln-pilot from 6dcc689, ask-on-risk ~530 authored lines. Separate from managed r12/v03. No publication.
Runner: implementations/peer-coherence-pilot/.venv/bin/python -B -m unittest discover -s datasets/ia-hln-pilot

## Specs
S1. “pero solo te vas a limitar modelos ya existentes? la idea es construir un neuvo modelo tambien” and “dale” to “construir el primer prototipo integrado IA-HLN, incluyendo un codificador recurrente y otro Transformer con atención”. Test the two encoders, energy balance, identifiable contributions and robustness to hidden flow directions.
S2. “explora alternativas y verifica al menos en pruebas conceptuales con los paises mas relevantes, incluyebdo colombia la novedad, buscando mantener buena prediccion, explicabilidad y inclueñyebdo las variables que has depurado.” “Entregar código, configuración y semillas del piloto.” Use matched controls and report results, not a publication claim.

## Tasks
- T1 S1 inline complete dff1c5b: integrated neural model and mathematical checks. No independent writers: evaluation depends on this interface.
- T2 S1/S2 inline complete a0832c5: run frozen national and linked studies then replay, compare and report.

## Log
L1. dale
L2. Acceptance of the integrated prototype after exploratory in-memory probes. Assumption: retrospective quarterly study; no cross-population flow substitution. Use existing local CPU environment. Rollback scoped to datasets/ia-hln-pilot and this log. RDD off globally. No existing command changes.
L3. T1: RED missing iahln module; fixed endpoint broadcasting; GREEN 4 tests incl corner enumeration, gradients and storage. 204 authored lines. Risk: none. No previous CLI. T2 uses the same forward and support functions.
L4. T2: RED missing pilot_ia and erase. First trial rejected nonalphabetic country order; preserve the release ordering and check the Cartesian time grid. GREEN: 6 tests, 29 predecessor tests. CPU 66 fits; CLI new-folder runs, diff -qr identical, existing directory refused exit 2. Risk: none. RDD off; 404 authored lines kept together for one executable pilot plus matching tests and report (608 total before tracking). Generated evidence excluded. No pre-existing CLI altered.
L5. National MAE pp: GRU ph .31971, attention ph .32900, B2 .32441, B3 .32865. GRU ph upper bound vs B3 +.02325 fails .020. Colombia .79152 vs .77173 B2/.68447 B3. Linked attention ph .40336 vs OLS .33409 and zeroing every sign .39614. No superiority claim. See datasets/ia-hln-pilot/README.md. Next research: evaluate stronger matched linked anchors on fresh dates. No revision, publication or transfer.
