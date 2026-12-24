# PSANH variants and LSTNet with country (development only, declared before any run)

Questions: does the pooled LSTNet stay behind PSANH once it also knows the economy, and does a change of architecture or loss improve PSANH?

- Data and folds: targets of 2012 to 2022 only, the frozen samples, labels, seeds (801, 802, 803), inner epoch selection and refit. No target dated 2023 or later is read, scored or plotted.
- LSTNet ladder: `lstnet+country` is the pooled LSTNet with the same country and group embeddings PSANH concatenates to its head, and no seasonal term; `lstnet+country+weight` adds PSANH's pandemic weight. With PSANH they form a nested ladder, so the last step reads the seasonal term alone. `lstnet+country` becomes a comparator whatever its errors are.
- PSANH variants, one change each, no tuning:
  - `huber`: Huber loss on errors scaled by the seasonal-naive error of each economy, threshold 0.5.
  - `path`: squared error of the forecast increments between consecutive horizons added with weight 0.5.
  - `recency`: training weights halved every ten years before the last training origin.
  - `highway8`: the autoregressive highway reads eight quarters instead of four.
  - `country-highway-weak`, `country-highway-strong`: the highway coefficients get a deviation by economy, shrunk to the shared ones (penalty 0.1 and 10 times the mean square), that is, partial pooling of the dynamics.
  - `ema`: exponential moving average of the weights (0.98), also used for the epoch choice.
- Measures: mean absolute error at one quarter, and its mean over the four horizons, over cells of the seed-mean forecasts.
- Selection folds 2012 to 2018. A variant is a candidate when both measures fall against the current PSANH. If two or more are candidates, one combination of all of them is run as a second round. The choice is the lowest average relative change of the two measures.
- Confirmation folds 2019 to 2022, read once, for the choice only: PSANH changes only if both measures fall and at least one of them has an economy-bootstrap 95% interval below zero (2,000 draws, seed 0). Otherwise PSANH stays as it is and the exploration is reported to the operator.
- The current PSANH must reproduce its stored development forecasts within 0.001 pp.
- The results of 2023 to 2025 of the current PSANH are known, so a changed PSANH scored there is exploratory; the seven prespecified contrasts stay those of the current one.

## Second amendment, 2026-12-24: PSANH without the country

Asked by the operator after the ladder showed that the country embedding makes LSTNet worse. Written before any of these arms ran and before the confirmation folds were read for any PSANH variant. The ladder had been read on 2012 to 2022, so the question is informed by the confirmation folds, and this is said wherever the result is reported.

- PSANH knows the economy in two places: an embedding concatenated to the head and the seasonal levels by economy. Three arms take it out:
  - `no-country-embedding`: the group embedding and the seasonal levels by economy stay.
  - `no-embeddings`: neither embedding; the seasonal levels by economy stay. It is the pooled LSTNet plus the seasonal term and the pandemic weight.
  - `no-country`: no country embedding and seasonal levels by group only; the group embedding stays.
- In every arm the inputs and the loss are still standardized by economy, as in the pooled LSTNet.
- Same measures and selection folds. Every arm that is a candidate is also run combined with the best-scoring candidate of the earlier rounds (their combination included), and the choice is the lowest score among all arms run. If no arm is a candidate, the choice of the earlier rounds stands. The confirmation rule does not change and is applied once, to that choice.

## Third amendment, 2026-12-24: the country embedding never trained

Found while checking the arms of the second amendment, before any of them ran. The country embedding and the head weights that multiply it both start at zero, so each one's gradient is zero and neither ever moves. The embedding is exactly zero in every stored network, the held-out ones included. Consequences:

- The current PSANH knows the economy only through its seasonal levels and its group embedding. `no-country-embedding` is the current PSANH and is not run.
- `lstnet+country` and `lstnet+country+weight` are LSTNet with the *group* embedding. What the ladder read as the effect of the country is the effect of the group embedding (and of its draws). Their files keep their names; reports call them by what they are.
- Two arms start the country embedding from standard normal draws, as the group embedding does, so that it trains: `country-live` (PSANH) and `lstnet+country-live` (LSTNet with group and country, no seasonal term nor pandemic weight). `country-live` against `psanh` answers whether PSANH is better without the country embedding; `no-country` and `no-embeddings` answer the rest.
- `country-live`, `no-embeddings` and `no-country` follow the selection rule of the second amendment. `lstnet+country-live` replaces `lstnet+country` as the comparator that knows the economy, whatever its errors are.
