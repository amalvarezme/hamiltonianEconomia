# Research decision: distinguish identifiable movement, rate exposure and predictive skill

**Provisional decision, 16 December 2026.** Pursue an applied methods paper on the limits
of directional labour-market explanations. Do not lead with a new Transformer, an
optimality claim, or a claim that port-Hamiltonian (pH) dynamics outperform Markov
models. A model can give useful, testable explanations of its own sensitivity while
remaining unable to identify the true mobility of workers. This is a targeted prior-art
challenge and a reproducible proof of concept, not exhaustive novelty clearance, a
journal ranking, an accepted thesis revision, or a guarantee of publication.

**Working title:** *When do labour-market flows matter for unemployment forecasts?
Identification, directional sensitivity and coherent prediction across countries.*

## Problem, objective and testable claims

- Problem: a forecast of aggregate unemployment can be accurate under contradictory
  worker-transition explanations. Conversely, learning directional flows may change
  gross transitions much more than aggregate predictions. Membership changes in matched
  samples can be larger than the projected contribution.
- Causes to distinguish: insufficient observations identify a set, not a trajectory;
  aggregation attenuates changes near a model's stationary reference; measurement
  differences or a weak statistical anchor can dominate the error.
- Objective: determine when the direction of E/U/I mobility is identified, how far it
  can move a one-step rate conditional on a model, and whether that movement improves
  predictions relative to strong, information-matched alternatives.
- H1: define and test an abstention rule when both current signs fit the data. Compare
  identified sets with linked survey tables where possible. **Falsifier:** a stated
  identification claim fails on an admissible table or observed linked flows violate
  the proposed independent restrictions.
- H2: at a fixed reference and pair traffic, test whether circulation with sufficient
  *forecast-time* exposure improves loss over reversible, trailing-mean and seasonal
  controls on held-out dates. **Falsifier:** changes to the model have headroom but do
  not yield gains over controls. Existing results give this warning.
- H3: a coherent, protected forecast is non-inferior against predeclared references and
  provides reproducible explanations. **Falsifier:** material degradation, inconsistent
  rate triples, or equal performance and greater explanation stability from a generic
  penalty. A deterministic cap is not empirical success.

## Closest prior art and threats

The following are reading priorities, not claims of a first discovery. Links identify
source publications or author manuscripts. Some evidence is abstract-level. The first
five deserve independent full-text review before a priority claim.

| Priority | Precedent and evidence | What is already known | Remaining test |
|---|---|---|---|
| 1 | [Borowczyk-Martins & Pacini, Economics Letters (2024)](https://doi.org/10.1016/j.econlet.2024.111650), [article](https://research.cbs.dk/files/103369887/1-s2.0-S0165176524001332-main.pdf) | Transition probabilities may be identified from repeated cross sections **under conditions**, including exclusion and relevance. | Two national margins alone are not that design. Test which additional measurements narrow the sign interval in Colombia. |
| 2 | [Bierkens, Non-reversible Metropolis-Hastings](https://doi.org/10.1007/s11222-015-9598-x) and [Seabrook & Wiskott, Neural Computation (2023)](https://doi.org/10.1162/neco_a_01611) | Skew stationary currents and additive reversibilization are established. | Exact conditional unemployment-ratio sensitivity over all feasible three-state currents, its worst case under uncertain starting shares and empirical utility are the narrower question. |
| 3 | [Michel & Siegle, Formal Error Bounds for the State Space Reduction of Markov Chains](https://arxiv.org/abs/2403.07618) | Transient and stationary aggregation bounds exist. | Mapping a predicted transition law to a rate is not necessarily lumping states. Test whether our envelope is a direct specialization before claiming mathematical originality. |
| 4 | [Zhang et al., Optimal reconciliation with immutable forecasts](https://arxiv.org/abs/2204.09231) and [Girolimetto et al., nonlinear reconciliation, preprint](https://arxiv.org/abs/2510.21249) | Forecast protection and nonlinear constraints including rates are not new. | Fixed-U, Euclidean, limited-U and in-training coherence are necessary controls. Do not market clipping as novel. |
| 5 | [Brave, Henken & Karger, Chicago Fed CHURN (2025)](https://www.chicagofed.org/publications/chicago-fed-letter/2025/506) | Flow-consistent unemployment forecasting with alternative signals, dimension reduction and shrinkage toward no change. | A national operational claim needs a bridge from linked to published rates, release lags and real vintages. |
| 6 | [Abowd & Zellner (1985)](https://doi.org/10.1080/07350015.1985.10509457) and [ILO Working Paper 35](https://webapps.ilo.org/static/english/intserv/working-papers/wp035/index.html) | Sample linkage, missingness and stock–flow discrepancies matter. | Survey-design error is not the same as our illustrative total-variation radius. Use replicate weights or a documented uncertainty model. |
| 7 | [Barnichon & Nekarda (2012)](https://www.brookings.edu/wp-content/uploads/2012/09/2012b_barnichon.pdf), [Barnichon & Garda (2016)](https://www.sciencedirect.com/science/article/pii/S0014292115001555) and [Bank of Finland (2024)](https://publications.bof.fi/items/b2bfc064-5ae2-4b12-8116-10727942960e) | Flows already inform unemployment forecasts across countries and horizons. | Compare to direct rate forecasting and simple smoothing, not just a reversible baseline. |
| 8 | [Monastiriotis et al. (2019)](https://doi.org/10.1057/s41294-019-00084-1), [IMF, Australia (2026), Annex I](https://www.elibrary.imf.org/view/journals/018/2026/011/article-A001-en.xml) | International transition dynamics, stationary stocks and continuous-time counterfactuals exist. | Match information, cohort and weights; do not attribute the state representation itself to the new study. |
| 9 | [Aristizabal-Ramirez, Santos & Torres, IFDP 1396 (2024)](https://www.federalreserve.gov/econres/ifdp/files/ifdp1396.pdf) and [Lasso-Valderrama (2020)](https://doi.org/10.32468/be.1120) | Latin American mobility is heterogeneous. Using another country's transitions is not a measurement for Colombia. | Keep Colombia in national forecasts. Seek independently linked transitions or validate partial bounds; do not turn annual urban estimates into monthly national flows. |
| 10 | [Mardt et al. (2020)](https://proceedings.mlr.press/v107/mardt20a.html), [Roth et al., NeurIPS (2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/48cf746df45ef6f74f53805136b4b348-Abstract-Conference.html) | Learning constrained Markov maps and stable pH systems has clear precedent. | Reversible controls, unanchored CTMC, isotropic and permuted costs are obligatory. No claim of unique pH dynamics from good forecasts. |
| 11 | [Skinner & Dunkel (2021)](https://doi.org/10.1103/PhysRevLett.127.198101) and [Peyré & Cuturi (2019)](https://arxiv.org/abs/1803.00567) | Hidden irreversibility and transport under known margins are established subjects. | A signed labour cycle, entropy production, a matrix norm and measured economic welfare are different objects. |

## What could survive peer review

**Known:** the algebra of transport margins, common stationary distributions,
weighted quadratic penalties and forecast reconciliation. **In tension:** treating
selected historical asymmetry limits as laws, or higher sensitivity as guaranteed
predictability. **Contradicted in this pilot:** universal superiority of the anchored
pH layer, use of the signed-current range as a prediction interval, or claiming a
unique circulation direction from a pair of Colombian stock compositions.
**Potentially original, subject to priority checks:** a linked decision procedure
that (i) abstains on nonidentified orientation, (ii) bounds aggregate sensitivity
over the full admissible current family, then (iii) tests whether the effect survives
matched-cohort mismatch and improves directional and aggregate loss separately.
The conceptual study measures all three, not the success of an integrated production
forecaster. A mathematical identity or a smaller MAE by itself is not that contribution.

The strongest study would mask the flow tables in a panel that actually has them,
apply stock-only bounds, then reveal tables out of time and out of country. Compare
the refusal rate, sign error conditional on answering, change in aggregate loss,
and rate distortion at equal coverage. Include a no-claim baseline and wrong-sign
placebos. Freeze the interval, measurement model, costs and thresholds on development
data; validate on later releases not used for design. Retain all failures. No
available release has yet established a detector of true economic irreversibility.

## Jury trace

| Question | Evidence | Remaining limit |
|---|---|---|
| Equation 168 duplicates prediction and free costates | Drop that loss. The [stock witnesses](BOUNDS.md) have exactly equal fit and mobility; a Serbian historical asymmetry hinge separates them. | A hinge calibrated on real flows is an extra empirical assumption; three subsequent violations rule out a universal cap. |
| Is this just supervision? | Three observed targets are explicitly supervised. Fixed-U and exact closure need no transition labels. The energy cost is a weighted penalty on deviations. | Calling the objective Hamiltonian does not make its weights uniquely identified. |
| Coherence during learning vs after | Matched free, soft, exact and post-projected corrections, with immutable-U and limited-U controls. | Exact training alone loses to post-reconciliation at h=1. Report it, do not substitute a guarded model for the training claim. |
| Margin and seasonal/statistical comparators | [Rate screen](FORECAST.md): 0.020 pp absolute and 5% relative before this run; one-sided bounds; same-quarter prior year and regression with SARIMA errors. | The data were already seen. Blocks are few and the tolerances exploratory. The [separate Colombian monthly check](MONTHLY.md) includes the literal same-month benchmark and SARIMA errors. No confirmatory claim. |
| Explainability and replication | [Attribution stability](RateResults/stability.csv), [frozen-current replay](CURRENT.md), [conditional sensitivity](ORBIT.md), settings, seeds, forecast-level outputs and tests. | Model effects, not causal hiring, separation or policy effects. |

**Recommendation:** lead with an identification and measurement paper. Keep coherent
forecasting as the decision application and pH as an ablated regularizer and diagnostic.
Only restore pH to the primary contribution if independently replicated gains persist
against matched non-Hamiltonian regularizers under genuinely different constraints, or
if a predeclared interpretability metric improves at matched predictive cost.
