# Flow-model comparator pilot (development only, declared before any run)

Question: is a per-country flow model in the spirit of Barnichon and Garda (2016) a feasible and informative comparator for the paper?

- Method: the paper's own equations, read from its open full text. Inflow and outflow rates of unemployment, forecast by the paper's per-country time-series model on past quarters only, then the two-state law of motion iterated to one to four quarters. Every departure forced by the data (inputs the paper uses and the panel lacks, quarterly against monthly rates, unadjusted rates and how their seasonality is handled) is listed; the comparator is called "flow model after Barnichon and Garda", never their model.
- Data: the Eurostat linked transition rates already in the panel; the economies and folds with at least 16 quarters of flows before the fold year. Coverage is reported first: if fewer than ten economies or fewer than four folds qualify, the pilot stops there.
- Folds: 2012 to 2022 where admitted. No target dated 2023 or later is read, scored or plotted.
- Contrasts on common cells, by horizon: the frozen hybrid, SARIMA (one quarter), the local linear model and persistence against the flow model, with the bootstraps of the paper.
- Decision rule: it enters the paper as an exploratory comparator if it is admitted in at least ten economies and four folds and its implementation passes its invariant tests, whatever its errors are. Its errors do not decide its inclusion.
