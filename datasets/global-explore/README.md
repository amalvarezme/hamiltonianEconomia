# Global model exploration (development data only)

Question: should the whole unemployment forecast live inside one pooled network, and how does it compare with the protocol's baselines under honest evaluation? Exploratory; no target from 2023 onward is ever built ([`keys`](explore.py) refuses it), so the v04 test period stays untouched.

**Design.** 723 Eurostat peer windows (target q, complete tables at q−4…q−1), one-quarter horizon, full-release scoring. Rolling origin: folds 2017–2022, each model trained on targets before the fold year; ridge penalty and epoch count are chosen on the latest earlier year, then the model is refit. Leave-country-out: same, but the evaluated country contributes no training target (its own past still enters its window). Seeds 801–803. Code: [explore.py](explore.py), [summarize.py](summarize.py), [tests](test_explore.py).

**Models.** Persistence and seasonal naive; per-country regression with SARIMA errors (protocol v04, abstains without 8 uninterrupted quarters, so most of 2022); pooled OLS (the v4 anchor) and pooled OLS with shrunk country effects; v4 (pooled OLS plus certified correction); one network whose level head holds the pooled linear design, a shrunk country level and a deep encoder term, plus the same certified correction (warm start from OLS, and cold start).

## U mean absolute error, percentage points

| Model | Rolling, all | Rolling, without 2020–21 | Country left out, all | Country left out, without 2020–21 |
|---|---:|---:|---:|---:|
| One network, deep level (attention) | **0.444** | **0.363** | 0.491 | 0.420 |
| One network, deep level (GRU) | 0.462 | 0.391 | — | — |
| SARIMA regression, per country | 0.486 | 0.411 | 0.486 | 0.411 |
| Persistence | 0.536 | 0.514 | 0.536 | 0.514 |
| One network, linear level only | 0.539 | 0.490 | — | — |
| v4 (OLS + certified correction) | 0.548 | 0.498 | 0.574 | 0.523 |
| Pooled OLS | 0.552 | 0.501 | 0.575 | 0.524 |
| Pooled OLS + country effects | 0.557 | 0.507 | 0.572 | 0.522 |
| Seasonal naive | 0.953 | 0.963 | 0.953 | 0.963 |

Each model is averaged over the windows it predicts; on the windows every model predicts the ordering is the same (rolling without 2020–21: deep attention 0.375, SARIMA 0.411, v4 0.532; country left out: SARIMA 0.411, deep attention 0.442, v4 0.563). Per-fold and per-group tables: `python3 summarize.py Results/rolling` and `Results/loco`.

## Findings

1. v4 is the pooled OLS in practice and loses to per-country SARIMA. The gain of the single network comes from the deep level term; moving the linear regressor inside alone changes nothing.
2. Countries seen in training: the single network beats SARIMA (0.363 vs 0.411 without 2020–21). Countries never seen: it still beats every pooled linear model but loses to SARIMA, which uses the country's own past. A new economy therefore needs its own training targets.
3. 2020 is lost by every learned model; persistence and SARIMA do best. 2021 has 4 windows (the 2021 survey break leaves one complete 2021Q1 table). Serbia, the only Balkan peer, has the largest error for every model.

## Limits

One horizon; full releases only (no masked scoring); no uncertainty; no statistical test; the box calibration uses pre-2015 tables that are also training targets here; fold 2022 of the country-left-out run was rerun after the inner-year fix (its `run.json` records the newer code digest). Not evidence for the paper until a deliberated protocol fixes the design before any test target is scored.
