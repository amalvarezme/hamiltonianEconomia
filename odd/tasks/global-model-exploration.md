# Global model exploration (v6 candidate)

Objective: decide, on development data only (targets before 2023, test never loaded), whether the whole forecast should live inside one pooled network with country effects, how to evaluate it (rolling origin plus leave-country-out with time blocking), which harmonized data could add Latin American and reference countries, and how to compare fairly against baselines. Branch `feat/ia-hln-v5`. Delivery: exploration code and results under `datasets/global-explore/`, then a proposal/protocol deliberation only if the operator decides. Runner: `implementations/unemployment-forecast/.venv/bin/python` (stdlib unittest).

## Specs

- S1. "explora como incluir la parte del regresor debtro de la misma red incluido el ajuste, queremos toda la prediccion dentro del mismo modelo y luego explora la incertidumbre"
- S2. "si, avanza con origen móvil y país fuera" — evaluate by rolling origin (primary) and leave-country-out with time blocking (secondary); never load test targets (2023 onward).
- S3. "el conjuntonde validacion es corto e incluye epoca covid que es una zona critica, explora como lidear con ese intervalo o como mejorarlo" and "porque hisotrico desde 2010? podemos ir mas atras?" — use 2010–2014 targets for training and report fold-by-fold, with and without 2020–2021.
- S4. "seria bueno mirar errores mae por pais y horizontes y buscar discusiones por pais y agrupadas desde la prediccion y la explicabilidad de nuestro modelo" — MAE per country and per regional group.
- S5. "revisa bien como incluir los paises latinos y los que teniamos de referencia, incluido colombia, busxamos una base de datos armonizada, si seguimos mezclando paises" — research only in this pass.
- S6. "revisa muy bien como configurar las comparaciones contra los modelos base (incluido los sugeridos por el jurado) si son entrenados por pais, no con tofas las vairables, es jusot la comparacion? ... que otras redes deberiamos contrastar entonces? el hamiltoniano sigue como parte de nuestra red?" — research and a recommendation; baselines in the exploration get the same information set where they can use it.
- S7. Operator chose option A ("A"): one mixed model; flows optional inputs for flow countries, Latin America rates-only (ILOSTAT, education).
- S8. "si, y deja tambien en el diseño los horizontes a probar" — download authorized: public ILOSTAT API (rplumber.ilo.org), 20 European peers plus MEX and PER, quarterly since 2000; design states the horizons.

## Tasks

| ID | Specs | Route | Status | Evidence |
|---|---|---|---|---|
| T1 | S1–S4 | inline | done (rolling + country-left-out; masked scoring and multi-horizon deferred) | datasets/global-explore/README.md |
| T2 | S5 | delegated research (read-only) | done | log L3 |
| T3 | S6 | delegated research (read-only) | done | log L3 |
| T4 | S1 (uncertainty) | inline, after T6 | open | |
| T5 | S7, S8 | inline | done | datasets/mixed-panel/{sources.py,fetch.py,raw/,DESIGN.md} |
| T6 | S7 | inline | open: build panel (one survey per country), linked-vs-official control, mixed-model run | |

## Log

- L1 2026-12-17 (user, verbatim): "antes de seguir, tener una red solo para sumar c a un regresor no es muy convincente, cuantos datos tenemos de entrneamiento, validation y test, que horizontes mediste, explora como incluir la parte del regresor debtro de la misma red incluido el ajuste, queremos toda la prediccion dentro del mismo modelo y luego explora la incertidumbre" / "y tienes modelos por pais? o estas mezclando paises? seria bueno mirar errores mae por pais y horizontes y buscar discusiones por pais y agrupadas desde la prediccion y la explicabilidad de nuestro modelo. aprovechando la maximo los historicos y las variables que tneemos. muestrsme como se arman los batch entrada salida y que variables consideramos y con que ventanas entrada salida" / "porque hisotrico desde 2010? podemos ir mas atras? el conjuntonde validacion es corto e incluye epoca covid que es una zona critica, explora como lidear con ese intervalo o como mejorarlo, no incluimos variables de educacion en los datos?" / "si, avanza con origen móvil y país fuera. revisa bien como incluir los paises latinos y los que teniamos de referencia, incluido colombia, busxamos una base de datos armonizada, si seguimos mezclando paises, y revisa muy bien como configurar las comparaciones contra los modelos base (incluido los sugeridos por el jurado) si son entrenados por pais, no con tofas las vairables, es jusot la comparacion? la flexibilidad de la red al poder incorporar mas paises y dichas variables puede ser parte de la novedad? que otras redes deberiamos contrastar entonces? el hamiltoniano sigue como parte de nuestra red?"
- L2 Facts established: pooled OLS anchor (no country effects) + certified c; 393/65/240 windows; one horizon; val 2021 has 4 windows because 2021Q1 (IESS break) has 1 complete table; Eurostat flows start 2010Q2 by design; Colombia only in E9 (monthly ILOSTAT rates plus quarterly CPI, FX, industry, advanced-education share, vacancies); probe e2e.py showed the validation set too thin to select a flexible level model.
- L3 Research: no harmonized quarterly flow source spans EU, Pacific Alliance and Balkans; ILOSTAT quarterly rates (ISCED education) harmonize rates; Latin American flows only from national panel microdata (Chile ENE, Mexico ENOE, Peru, Brazil; Donovan-Lu-Schoellman QJE 2023 access table); Colombia has no quarterly flows. Fair comparison needs an information ladder (local, pooled, pooled + country effects, pooled + covariates, network); flexibility is an enabling design, not novelty; contrasts: pooled ARX with effects, global LightGBM, DLinear, DeepAR or TFT; Hamiltonian kept as a structural prior tested by J/R ablation and small-data transfer.
- L4 Results (datasets/global-explore/README.md): rolling without 2020-21, one network deep level 0.363 vs SARIMA 0.411 vs v4 0.498; country left out 0.420 vs SARIMA 0.411 vs v4 0.523. Next: operator decision on the v6 direction.
- L5 2026-12-17 ILOSTAT fetched for 29 countries (8 indicators, quarterly, since 2000); MEX 2000Q2.., PER 2001Q2.. (three surveys), COL two surveys, POL and DOM two. DESIGN.md written with horizons h=1..4 (h=1 primary, certificate only at h=1).
