# Latin America–Balkans quarterly labour panel
Build a new peer-country comparison without changing historical datasets. Branch: feat/latam-balkans-panel; ask-on-risk (~330 authored lines).
Runner: python3 -B -m unittest discover -s datasets/latam-balkans-panel

## Specs
S1. “si” to “construyamos el nuevo dataset internacional armonizado, descargando las fuentes estadísticas públicas oficiales sin credenciales” — retain traceable public inputs and check the observed coverage of the three rates.
S2. “no es necesario que comombua sea el centro de este trabajo, debe estar si, pero no necesariamente es el centro, si queremos contradtar paises de latinoamerica con otros de contraste” — include Colombia as a peer and check equal treatment. Working scope from discussion: COL, CHL, DOM, URY vs MKD, MNE, SRB, 2015Q1–2025Q4.

## Tasks
- T1 [S1, S2] complete (ae2006b) — inline, one coupled dataset build (source mapping delegated); no independent writer units. Check observations, definitions, breaks, missingness, reproducibility and regional weights.

## Log
L1. si, pero no es necesario que comombua sea el centro de este trabajo, debe estar si, pero no necesariamente es el centro, si queremos contradtar paises de latinoamerica con otros de contraste
L2. Parent panel already contains labour-force counts and unemployment but not comparable participation and employment ratios. Use anonymous official requests, never splice national headlines or interpolate into the common quarterly sample. No publication.
L3. Same anonymous research client as the earlier project: collected 10 ILOSTAT and 2 Eurostat snapshots (UTC 2026-12-16). All 308 national rows have observed rates and stocks. The separate education share is present in 296 rows, 34 common quarters. No first-release claims.
L4. RED missing builder; GREEN 2 focused and 6/6 full offline tests, including source readback, rerender, stock checks and regional contrasts. git diff --cached --check clean. Risk: none (new isolated snapshot and standalone tools). ae2006b: 382 authored lines, generated observations excluded. RDD disabled globally, no native review. Historical inputs and proposals unchanged.
