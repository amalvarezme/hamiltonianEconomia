# Colombia and Latin America: usable evidence and next measurements

## Colombia — a historical benchmark, not quarterly observations

[Francisco Lasso-Valderrama (2020), Borradores de Economía 1120](https://doi.org/10.32468/be.1120),
[Table 2, PDF p. 16](https://repositorio.banrep.gov.co/bitstream/handle/20.500.12134/9879/be_1120.pdf#page=16),
reports mean **annual** transitions reconstructed from retrospective DANE household
survey questions. The surveys are from the second quarter, every other year in 1986–2000
and annually in 2001–19. The source notes interpolation and Hodrick–Prescott smoothing.
The ten urban areas are Bogotá, Medellín, Cali, Barranquilla, Manizales, Bucaramanga,
Pasto, Villavicencio, Pereira and Cúcuta, including their metropolitan scope where applicable.
The paper rejects a single time-homogeneous transition matrix. A Q2 survey is **not** a Q1→Q2 flow.

[Raw numerical extract](reference_raw/colombia.csv): the left panel of Table 2 as shares of
each group's working-age population. The original state order is A (salaried), N (other
employment), D (unemployed), I (inactive). The first letter is the origin, as in the
paper's section 5. Use AA and NN once; do not also count AA1/AA2 or NN1/NN2. For example,
EE = AA + AN + NA + NN and EU = AD + ND. The loader verifies the 16 disjoint shares
before combining them. A published share rounded to 0.001 is not an exact count.

[Historical output](colombia_historical.csv) contains nine **overlapping** breakdowns:
total; head/non-head of household; men/women; 12–25/26+; with/without higher education.
These are neither nine independent dates nor the same ages or education bins as the
international forecast panel. The total's joint shares sum to 1.001 due to precision.
Our conditional probability p_UE = (DA + DN)/(DA + DN + DD + DI) = 0.044/0.078 ≈ 0.564.
This is a **ratio of rounded average shares**, not the average of yearly conditional
probabilities printed on the right of Table 2. The latter need origin-specific weights
to aggregate A and N. No matrix root, annual-to-quarter conversion or out-of-sample
validation against these pooled averages is justified. No kappa score is assigned.

For an up-to-date Colombian test:

1. **Current quarterly forecasts:** use the existing official ILOSTAT stocks and rates.
   The [GEIH non-employed dictionary](https://microdatos.dane.gov.co/index.php/catalog/819/data-dictionary/F66?file_name=No+ocupados)
   includes weeks of search (P7250), time since last job (P7440) and reason for leaving
   (P7450). They can constrain scenarios, not identify all nine transitions. The published
   duration series is a check on a proxy, not a linked U→E rate.
2. **Independent measurement:** ask DANE for aggregate matched flows, if available, with
   age universe, geographic scope, reference interval, matching/attrition protocol,
   longitudinal weights, standard errors and redesign notes. Otherwise first check the
   [ELCO longitudinal survey](https://www.dane.gov.co/index.php/estadisticas-por-tema/pobreza-y-condiciones-de-vida/encuesta-longitudinal-de-colombia-elco)
   across compatible waves. Do not interpret ordinary household cross-section keys as
   stable person identifiers, or formal payroll exits as unemployment.
3. **If only margins are observed:** for a genuinely closed common cohort of size N, each
   origin–destination count lies between max(0, origin + destination − N) and
   min(origin, destination). Stocks alone leave four free entries in a 3×3 table with
   fixed margins. Entries/exits, population changes and survey errors require additional
   uncertainty bounds. Any such scenarios must remain separate from measured targets.

## Regional extensions

- **Uruguay** is the strongest directly measured Latin American sequence here. Use its
  monthly transitions on their own time scale; see [limits and supporting releases](LATIN_SOURCES.md).
- **Costa Rica:** [BCCR Programa Macroeconómico 2016–17, Box 2,
  Table 2.1, PDF p. 20](https://infofiscal.conare.ac.cr/index.php/repositorio/category/4-bibliografia.html?download=151%3Abccr-2016-programa-macroeconomico-2016-2017#page=20),
  using INEC's ECE, gives a national quarterly matrix for 2015-Q2→Q3.
  The [published percentages](reference_raw/costa_rica.csv) are kept unchanged, including
  the U row summing to 100.1. Divide by the displayed row sum for p_ij. It is a single
  benchmark, not a time series. The [ECE rotating design](https://inec.cr/wwwisis/documentos/INEC/ECE/Metodos_y_Procedimientos_ECE_2012.pdf#page=54)
  makes further matched releases worth requesting.
- **Mexico and Brazil:** prioritize quarterly panels. [ENOE](https://www.inegi.org.mx/contenidos/programas/enoe/15ymas/doc/manual_entrevistador_enoe.pdf#page=16)
  and [PNAD Contínua](https://www.ibge.gov.br/biblioteca/visualizacao/livros/liv102176.pdf#page=2)
  revisit sampled dwellings. Five visits do not guarantee five observations for the same
  individuals. First obtain validated longitudinal linkage, weights and representativeness.
- **Dominican Republic:** [BCRD study, p. 17](https://cdn.bancentral.gov.do/documents/biblioteca/documents/2025-primero-completo.pdf?v=1773532800170#page=17)
  documents an 80% dwelling overlap across consecutive quarters. Its initially employed
  group alone cannot supply all three origin rows.
- For Chile, Peru and Argentina, see the [checked sources and exclusions](LATIN_SOURCES.md).
  No personal records were requested or linked for this release.

The two numeric extracts are narrowly transcribed facts. [Their manifest](reference_raw/manifest.json)
identifies each source, PDF checksum at retrieval and extract checksum. The PDFs are not redistributed.
