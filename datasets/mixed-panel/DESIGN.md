# Mixed-panel design (option A, exploratory)

One pooled model for Europe, the Balkans and Latin America, with one harmonized target for every country and labour-market flows as optional inputs. Development targets end in 2022; 2023–2025 stays untouched until a deliberated protocol freezes the design.

## Data

| Block | Countries | Source | Role |
|---|---|---|---|
| Rates, stocks, education, duration | 19 European peers, SRB, MNE, MKD, COL, CHL, MEX, PER, URY, DOM | ILOSTAT quarterly LFS, NSA, ages 15+ (education 25+), retrieved 2026-12-17 ([sources.py](sources.py), `raw/manifest.json`) | Target and common inputs |
| Flow tables E/U/I (thousands, 15–74) | European peers, SRB, MKD; MNE partial | Eurostat `lfsi_long_q` (`datasets/international-labour-flows`) | Optional input with an availability mask; enables the certified correction |

- One survey per country: the ILOSTAT `BA` series with the longest continuous coverage; no splicing across surveys. Breaks reset histories; no imputation.
- Germany 2020–21 and other gaps stay missing; Peru's duration series ends in 2022.
- Control before modelling: where both exist, compare the Eurostat linked unemployment share with the ILOSTAT rate (level gap, correlation of quarterly changes). If changes do not co-move, flows cannot inform the official target and stay a separate analysis.

## Target and horizons

- Target: ILOSTAT unemployment rate, ages 15+, percent, at quarter o+h from origin o (the last fully published quarter).
- Horizons h = 1, 2, 3, 4 quarters, direct strategy: one output per horizon from a shared encoder, trained jointly. h = 1 is primary; h = 4 is the annual-planning secondary.
- The certified correction is defined only at h = 1 (it concerns the transition into the next quarter from the pending release). For h > 1 report level forecasts and whether the h = 1 certified direction persists in the multi-step path; no certificate is claimed there.
- Training for fold year Y uses only targets dated before Y, so the last origin used at horizon h is the quarter 4Y − h − 1.

## Inputs

- Window of L quarters ending at the origin, L ∈ {4, 8, 12} (8 by default): participation, employment and unemployment rates; labour-force shares by education (4 ISCED aggregates); unemployment rate by education; long-term (12+ months) share of unemployed; quarter dummies; availability masks for every block.
- Static: country embedding (shrunk; zero for an unseen country) and group indicator.
- Regimes: COVID indicator (2020Q2–2021Q1) and post-break indicators (2021 EU survey regulation; national breaks).
- Optional: last available flow table and its masked release, as in v4.

## Model

- Level head: pooled linear term on the same observable design + shrunk country level + deep encoder term (the variant that won the development exploration in `datasets/global-explore`).
- Certified correction head (h = 1, flow countries only): unchanged Eq. 6 certificate on the identified net cycle.
- Hamiltonian: a structural prior on the latent E/U/I dynamics (skew-symmetric transfers J plus dissipation R). Ablation: free linear, tanh/softsign, J only, R only, J+R, and post-hoc projection. Claimed as structure (coherence, small-data transfer), not as an accuracy driver.

## Evaluation

- Primary: rolling origin, folds by year (2010–2022 where history allows), hyperparameters chosen on the latest earlier year and refit. Report each fold; aggregate with and without 2020–2021.
- Secondary: leave-country-out with time blocking (transfer to an unseen economy) and leave-group-out (for example all Pacific Alliance countries).
- MAE in percentage points by horizon, country and group (Europe, Balkans, Pacific Alliance, other Latin America); paired block bootstrap by date with Holm correction.
- Information ladder, all at the same origins and inputs where the model can use them:
  1. Local, own history: seasonal naive, persistence, SARIMA / regression with SARIMA errors per country.
  2. Pooled, no covariates: pooled AR with country effects.
  3. Pooled with covariates: pooled ARX with country effects (ridge), global LightGBM.
  4. Neural contrasts with the same inputs: DLinear, DeepAR or TFT with country as a static covariate, the v4 GRU/attention controls.
  5. Proposed network.
  Gains between rungs 1 and 3 are information gains; only rung 4 versus 5 is an architecture claim.
- Uncertainty, after the point model: adaptive conformal intervals by group and horizon, and the seed ensemble spread.

## Open choices for the operator

- Whether Uruguay and the Dominican Republic stay in (they are outside the Pacific Alliance).
- Whether h = 2 and 3 are reported or only h = 1 and 4.
