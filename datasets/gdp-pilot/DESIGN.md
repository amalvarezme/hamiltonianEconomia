# GDP input pilot (development only, declared before any run)

Question: does real GDP growth, added as one more masked input, lower the error of the frozen hybrid enough to justify redesigning the paper's model?

- Data: quarterly real GDP. Eurostat `namq_10_gdp` (chain-linked volumes, not seasonally adjusted; adjusted only where the former is missing, recorded per economy) for the 22 European and Balkan economies; the World Bank Global Economic Monitor for Latin America. An economy without a series keeps a masked channel. Input: the four-quarter log growth rate, times 100, which removes the seasonal pattern whatever the adjustment.
- Folds: 2012 to 2022, the frozen code, settings, seeds 801-803 and fold rules. No target dated 2023 or later is read, scored or plotted.
- Arms: (A) the frozen hybrid, stored predictions; (B) A plus GDP growth up to the origin quarter; (C) A plus GDP growth lagged one quarter, the conservative publication lag; (D) placebo, A plus the GDP growth of another economy, assigned by one fixed permutation without fixed points, seed 0. The same input is added to the per-country local linear model and to the pooled ridge with all inputs.
- Contrasts: B-A, C-A, D-A and B-D, paired absolute-error differences by horizon on common cells, quarter and economy bootstrap, 2,000 draws, seed 0. Main table without folds 2020 and 2021, as in the development tables; those two folds apart.
- Decision rule: GDP is worth a redesign only if, at one or at four quarters, arm B and arm C both have one-sided 95% upper bounds below zero against A under both resamplings, B also beats the placebo D in the point estimate, and no horizon worsens by more than 0.01 pp in the point estimate. Otherwise it stays out, and the pilot is reported as a negative or inconclusive result.
- Limits: GDP is read as revised today, not as first released, so any gain is an upper bound of the real-time gain. The hybrid was selected on these folds without GDP.
