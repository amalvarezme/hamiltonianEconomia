# PSANH on the whole path under origin-based folds (development only, declared before any run)

Asked by the operator on 2026-12-24: follow time-series cross-validation strictly, win on the whole path, stay competitive at one quarter, keep the explainability.

**What was wrong.** The earlier folds are cut by the date of the target. A forecast four quarters ahead of 2023 Q1 is issued from 2022 Q1 by a model fitted on targets up to 2022 Q4, that is, on values dated after the origin (never the target itself). The inner choice of the epochs and of the ridge penalty has the same defect. One-quarter forecasts are not affected.

**Folds here.** Fold Y holds the four origins from the last quarter of Y-1 to the third quarter of Y. Every model of the fold is fitted once on targets dated before Y, so nothing it sees is later than its first origin. The inner choice uses the origins of fold Y-1 and the models fitted on targets before Y-1, scored on every horizon whose target is dated before Y. The same folds hold for every comparator. SARIMA is refitted at each origin on data up to it, as before.

**Data.** Targets of 2012 to 2022, the frozen samples and seeds 801 to 803. No target dated 2023 or later is read.

**Arms**, one change each to the current PSANH, no tuning: `recency` (weights halved every ten years), `highway8`, `country-highway` (penalty 0.1), `huber` (threshold 0.5), `absolute` (absolute error scaled by the economy's seasonal-naive error), `no-group` (no group embedding), `decay` (weight decay 0.1), `dropout` (0.4), `ridge-line` (the pooled ridge, warm-started, in place of the highway). `ridge-blend` is the average of PSANH and the pooled ridge with fixed weight 0.5. Every arm keeps exact group Shapley values and the seasonal levels by economy; the blend keeps them because attributions of an average are the average of the attributions.

**Comparators:** persistence, seasonal naive, SARIMA, pooled ridge, gradient boosting, pooled LSTNet. LSTNet and PSANH are also run with ten seeds (801 to 810); that is a property of the evaluation given to both networks, not an arm. The average of PSANH and SARIMA is reported as a reference and cannot be chosen, because SARIMA has no Shapley value here.

**Measures.** Mean absolute error of the whole path (four quarters, origins with four observed targets) and at one quarter (same folds, every origin), on the seed-mean forecasts.

**Selection:** origins whose four targets are dated 2012 to 2018. A candidate lowers the path error against the current PSANH and raises the one-quarter error by at most 1%. With two or more candidates, one combination of the two best is run as a second round. The choice is the lowest path error.

**Confirmation:** origins of folds 2019 to 2022, read once, for the choice only. PSANH changes only if its path error falls with an economy-bootstrap 95% interval below zero (2,000 draws, seed 0) and the one-quarter error rises by at most 1%.

**What this cannot show.** Both windows were read before for some of these arms under the earlier folds, and 2023 to 2026 is known for the current PSANH. A changed PSANH scored on 2023 to 2025 is therefore exploratory, and the seven prespecified contrasts stay those of the current one.

## Amendment, 2026-12-24: second round (written after the selection origins were read, before any confirmation fold ran)

The first round gives two candidates: `ridge-line` (path error 5.2% lower) and `absolute` (3.5% lower). The rule asks for their combination, `ridge-line&absolute`.

The reference average of PSANH and SARIMA lowered the path error by 11.7% and the one-quarter error by 7.0%. It was barred because SARIMA had no Shapley value here. That bar is lifted under a condition: the SARIMA forecast is a linear function of the economy's own unemployment and of its participation and employment, so with its coefficients held fixed it can be masked by input group like the network. An average has the average of the attributions. The change is informed by the selection result and is reported as such.

- New arms: `+SARIMA` added to any arm is the average of both forecasts with fixed weight 0.5, and the arm alone where SARIMA has no forecast. It is evaluated for `psanh`, `ridge-line`, `absolute` and `ridge-line&absolute`.
- Control: the same average for the pooled LSTNet, ridge and gradient boosting. If one of them matches the chosen arm, the gain belongs to the combination and not to PSANH, and this is said.
- Choice: the lowest path error on the selection origins among all candidates of both rounds. The confirmation rule does not change and is applied once, to that choice. The other arms are not read on the confirmation folds, except the controls beside the choice.
- Adoption also needs the exact group Shapley values of the chosen arm, with their efficiency check.

**Choice after round two (selection origins): `ridge-line+SARIMA`.** Recorded before the confirmation folds ran; `select.txt` holds the reading.

## Outcome, 2026-12-24

The choice is **not confirmed**: on the origins of 2019 to 2022 its path error is 0.7% lower than PSANH's (interval [-0.055, +0.042]) and its one-quarter error 2.2% higher, against a limit of 1%. By the rule PSANH does not change. In the same origins the choice has a lower path error than SARIMA, the ridge, gradient boosting, LSTNet and the averages of the last three with SARIMA (`confirm.txt`). Post hoc (`by_fold.txt`): the shortfall comes from fold 2021, whose training ends in the pandemic; the path error is lower or equal in the other ten folds. The Shapley values of the average were not computed. No forecast of 2023 or later was read.
