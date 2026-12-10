<!-- proposal-workspace:artifact:v1 -->
# Constraint-Regularized Labor Forecasting with Hypothetical Training Control

## This proposal separates testable unemployment forecasts from a stylized training-policy simulation

Constraint-Regularized Labor Forecasting with Hypothetical Training Control. This proposal separates testable unemployment forecasts from a stylized training-policy simulation.

## Accepted scientific brief

Unemployment prediction in Colombia is a dynamic socioeconomic problem: a low-error forecast can still be institutionally implausible, structurally incoherent, or uninformative for labor policy. The accepted brief proposed socially informed deep learning, uncertainty-aware prediction and comparative transfer across Pacific Alliance and selected Balkan economies. The subsequent deliberation restricts Hamiltonian claims to an explicitly hypothetical control model; it does not infer a real training-program effect.

**Proposal constellation:** [View the proposal in the SOTA atlas](research-concept-constraint-regularized-labor-forecasting-with-hypothetical-t-r02.graph.html).

## Central problem and pillars

**Central problem:** Economic admissibility and month-to-month temporal fidelity of Colombian unemployment forecasts are not established by low aggregate prediction error.

**C1 - Labor accounting:** Jointly forecast employed people $E_t$, unemployed people $U_t$, and labor force $L_t$, deriving the unemployment rate from the forecast counts. Compare a soft accounting constraint with the identical architecture without it.

**C2 - Temporal prediction:** Test whether training-only temporal regularization improves the direction of observed monthly unemployment changes. Measure forecast error separately; do not call a generic smoothing penalty Hamiltonian.

**C3 - Hypothetical policy dynamics:** Simulate training among employed workers with separate trained and untrained stocks, lower subsequent separation risk for trained workers, and a finite training-slot budget; no automatic employment of unemployed workers. A control-theoretic Hamiltonian applies only to this declared simulation. Cross-bloc predictive transfer is secondary and does not establish a transferable policy effect.

## Hypotheses and evaluation limits

**H1 (C1):** Relative to a zero-accounting-penalty ablation with the same architecture and training splits, the accounting-regularized predictor reduces out-of-sample labor-identity violations on observed count targets. Report predictive error independently.

**H2 (C2):** Relative to a zero-temporal-penalty ablation with the same architecture and training splits, the temporally regularized predictor improves month-to-month directional accuracy of unemployment-rate changes on consecutive observed holdout months. Define treatment of unchanged rates and minimum eligible pairs before evaluation.

**H3 (C3, simulation only):** Under a prespecified family of hypothetical positive training-efficacy and decay scenarios, a nominally optimized training schedule has lower worst-scenario discounted simulated unemployment than a fixed number of trainees per period subject to the same budget and eligibility limits. This can fail outside the nominal scenario, says nothing about a real SENA intervention, and requires reporting actual simulated expenditure and all scenario outcomes. Include zero efficacy as a separate negative-control scenario, where strict improvement cannot be expected.

The monthly panel has 517 missing values in its original monthly unemployment column. Its effective series interpolates annual points that can include years after the prediction origin. For each split, reconstruct training inputs and targets only with releases available by the forecast origin; score H1-H2 only against independently observed holdout values. Release timestamps and the provenance of all nine countries remain unverified, so these hypotheses are not yet executable. The current hiring and separation columns are derived proxies, not independent measurements of labor flows. No causal effect parameter is estimated from this panel.

## Predictive definitions

For positive predicted labor force, define the rate and normalized accounting residual:

$$
\hat u_t=100\frac{\hat U_t}{\hat L_t},\qquad
\mathcal L_{\mathrm{acc}}=\frac{1}{|\mathcal T|}\sum_{t\in\mathcal T}
\left(\frac{\hat E_t+\hat U_t-\hat L_t}{\max(\hat L_t,\varepsilon)}\right)^2.
\tag{1}
$$

Train on each split with predictive loss on its available targets and a separately ablated, robust temporal penalty on predicted rate curvature; fit all scales and weights using training data only:

$$
\mathcal L_{\mathrm{train}}
=\mathcal L_{\mathrm{pred}}+\lambda_{\mathrm{acc}}\mathcal L_{\mathrm{acc}}
+\lambda_{\mathrm{temp}}\mathcal L_{\mathrm{temp}},\qquad
\mathcal L_{\mathrm{temp}}
=\frac{1}{|\mathcal T'|}\sum_{t\in\mathcal T'}
\rho_{\eta}\!\left(\hat u_{t+1}-2\hat u_t+\hat u_{t-1}\right).
\tag{2}
$$

Here $\rho_{\eta}$ is a robust Huber loss with threshold $\eta>0$, $\varepsilon>0$, and the sets, thresholds and coefficients are chosen without future holdout labels. The temporal penalty is not a physical conservation law. H2 evaluates the sign of observed changes, not the penalty itself.

## Explicit hypothetical Hamiltonian

This is a stylized within-simulator control problem, not a fitted policy-effect model. For each simulation fix a labor force $L>0$ and let $x_t=(U_t,K_t,B_t)$ denote unemployed people, trained employed people who retain an active training status, and remaining budget measured in training slots. Employed people are $E_t=L-U_t$, so $0\leq K_t\leq E_t$. The policy control $A_t$ is the number of *eligible employed* workers enrolled after the current month's separations and hiring. Hiring probability $\mu\in[0,1]$, baseline separation log-odds $\alpha$, training efficacy $\theta\geq0$, status decay $\delta\in[0,1]$, and the initial budget $B_0=B$ are declared scenario assumptions, not estimates from the paper's panel.

Define trained and untrained separation probabilities, actual separations, baseline hires, and the eligible pool after those flows:

$$
q_T=\sigma(\alpha-\theta),\quad q_N=\sigma(\alpha),\quad
S_t^T=q_TK_t,\quad S_t^N=q_N(E_t-K_t),\quad
H_t=\mu U_t,\quad R_t=(1-q_N)(E_t-K_t)+H_t.
\tag{3}
$$

With $A_t\in[0,\min(A_{\max},B_t,R_t)]$ and no same-month training effect, define the conserved labor-flow transition:

$$
U_{t+1}=U_t+S_t^T+S_t^N-H_t,\quad
K_{t+1}=(1-\delta)(1-q_T)K_t+A_t,\quad
B_{t+1}=B_t-A_t,\quad E_{t+1}=L-U_{t+1}.
\tag{4}
$$

Thus training changes the separation probability only from the next step, trained workers who separate leave the trained-employed stock, and new hires enter the eligible untrained pool. On the declared probability and control bounds, $0\leq U_{t+1}\leq L$, $0\leq K_{t+1}\leq E_{t+1}$ and $B_{t+1}\geq0$ follow by construction. A constant labor force is a deliberate simplification restricted to this simulator, not a claim about Colombian labor-force participation.

For discount factor $\gamma\in(0,1]$, minimize simulated discounted unemployment alone, subject to a finite horizon and the above budget and eligibility bounds. Set $F_\vartheta(x_t,A_t)$ to exactly the first three state transitions in (Ec. 4), where $\vartheta=(\alpha,\mu,\theta,\delta,L)$ denotes the prespecified scenario parameters. The discrete-time Hamiltonian is:

$$
J(A)=\sum_{t=0}^{T-1}\gamma^t\frac{U_t}{L},\qquad
\mathcal H_t(x_t,A_t,p_{t+1};\vartheta)
=\gamma^t\frac{U_t}{L}+p_{t+1}^{\top}F_\vartheta(x_t,A_t).
\tag{5}
$$

Here $p_t$ is the co-state, not a physical momentum. On interior feasible states, forward state dynamics, backward co-state recursion and bounded minimization take the following necessary-condition form:

$$
x_{t+1}=\frac{\partial\mathcal H_t}{\partial p_{t+1}},\qquad
p_t=\frac{\partial\mathcal H_t}{\partial x_t},\qquad
A_t\in\operatorname*{arg\,min}_{0\leq A\leq\min(A_{\max},B_t,R_t)}
\mathcal H_t(x_t,A,p_{t+1};\vartheta).
\tag{6}
$$

At active state-dependent bounds, the co-state conditions additionally require the appropriate constraint multipliers and transversality; (Ec. 6) is not a claim that an unconstrained derivative vanishes at a boundary. H3 evaluates a nominal-scenario optimum in *other* prespecified scenarios using the same fixed announced schedule truncated to available eligibility and remaining budget, against a fixed-capacity-per-period schedule with the same feasibility rule. Report each schedule's realized training slots, not just the budget cap. There is no measured causal training effect or real-world optimal policy claim. The nine-country transfer experiment belongs solely to the predictor.
