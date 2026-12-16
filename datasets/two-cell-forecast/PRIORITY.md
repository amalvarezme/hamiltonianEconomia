# Novelty audit · 2026-12-16

Targeted challenge, not an exhaustive systematic review, patent search, or
formal acceptance of a revision. Searches used combinations of two-way tables,
linear invariants, cell suppression and audit, transport cycle decomposition,
minimax coordinate acquisition, optimal recovery, missing features, worker
flows, and unemployment forecasting. The question was whether any source
already supplies the **same guarantee and algorithm**, not whether it uses
the name IA-HLN. These papers delimit what cannot be claimed.

| Closest precedent | Prior result or concern | Specific difference to test |
|---|---|---|
| [Kao & Gusfield (1993)](https://doi.org/10.1137/0406037) and [Kao](https://doi.org/10.1137/S0097539793253589) | Invariance of linear combinations under suppressed cells, graph cycles and protection of analytic information. | We need a magnitude, not just a zero-width test: optimize the largest possible response gap over all answer pairs **before** seeing either answer. |
| [Fischetti & Salazar González (2000)](https://doi.org/10.1080/01621459.2000.10474282) and [US Census audit programs](https://www.census.gov/content/dam/Census/library/working-papers/2001/adrm/rr2001-01.pdf) | Suppression pattern optimization and bounds using linear constraints are established. | The observation objective is reversed. A generic two-table LP can also solve our problem; the proposed specialization is a closed-form six-candidate operator for the rank-two case with a trained context-specific score. |
| [Müller & Regensburger (2016)](https://doi.org/10.3389/fgene.2016.00090) | Conformal decomposition and its dimension bound are classical. | The proof uses those ideas, not a new decomposition theorem. The common residual construction and explicit bottleneck packing specialize them to the pre-acquisition problem. |
| [Foucart, computational optimal recovery](https://foucart.github.io/publi/OR_Uncertainty_v2.pdf) | Worst-case recovery of linear functionals under incomplete observations. | Half-diameter optimality in one dimension is elementary. The contribution is the operator that computes this ex ante loss for all allowed table queries and feeds the loss into an unemployment model. |
| [Shim et al. (2018)](https://proceedings.neurips.cc/paper/2018/hash/e5841df2166dd424a57127423d276bbe-Abstract.html) | Joint acquisition and prediction under feature costs. | Here the choice is conditional on margins but simultaneous, not sequential. It is exact for a frozen score over all feasible hidden tables, not learned for expected predictive performance. |
| [Liu, Zachariah & Stoica (2020)](https://arxiv.org/abs/1912.07226) | Robustness relative to an oracle with features unavailable at prediction. | Our ambiguity set couples cells by conservation and changes with measured margins. Recovery fidelity and observed target loss are different estimands. |
| [Borowczyk-Martins & Pacini (2024)](https://doi.org/10.1016/j.econlet.2024.111650) and [Kónya (2016)](https://ideas.repec.org/p/has/discpr/1602.html) | Partial or assumption-dependent identification from repeated labor snapshots. | No reconstruction of individual transitions from cross sections is assumed. Full flow supervision is used historically; acquisition is simulated on linked tables only. |
| [Barnichon & Nekarda](https://www.brookings.edu/wp-content/uploads/2012/09/2012b_barnichon.pdf), [Chicago Fed CHURN](https://www.chicagofed.org/publications/chicago-fed-letter/2025/506) and [Lasso-Valderrama (2020)](https://doi.org/10.32468/be.1120) | Worker flows in forecasting, including an existing Colombian line of work. | The experiment compares fixed and context-dependent information budgets for one and the same score. Historical Colombian evidence is a separate demonstration. |
| [Roth et al. (2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/48cf746df45ef6f74f53805136b4b348-Abstract-Conference.html) | Stable neural port-Hamiltonian dynamics are prior art. | Neither the minimax proof nor the empirical advantage in diameter requires that backbone. Keep it as a controllable inductive bias, not the priority claim. |

**Narrow claim supported by the artifact.** We derive and implement a
rank-two cycle formula for selecting two raw measurements of a table with
given margins, couple it to a neural coefficient map that is blind to hidden
entries, and document the divergence between score recovery guarantees and
realized unemployment forecasting across periods. No reviewed source supplied
that complete result. The diameter reduction is relative to a fixed query
policy, never to a general LP computing the same optimum. The second method
in witness.py is an equivalent independent solution, not a competing accuracy
baseline.

**What would overturn it.** An earlier equivalent width formula under a
different name narrows the mathematical claim to application and implementation.
A prior equivalent learned design would remove the model claim. If the users
of the official tables always see all nine entries, the deployment motivation
requires a different partial-release setting. A rigorous submission should
check citation chains in statistical disclosure control and query complexity,
obtain an actual partial-release use case, and pre-register comparisons to an
expected-loss acquisition rule on a genuinely unused release.
