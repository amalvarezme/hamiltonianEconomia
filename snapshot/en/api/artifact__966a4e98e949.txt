<!-- proposal-workspace:artifact:v1 -->
# Shapley-Explained Seasonal Autoregressive–Neural Hybrid for Pooled Unemployment Forecasting, with Port-Hamiltonian Cycle Readings

**Proposal constellation:** [View the proposal in the SOTA atlas](research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r25.graph.html).

**Scope.** Quarterly forecasting of the harmonized ILOSTAT unemployment rate, ages 15 and over, one to four quarters ahead, for 28 economies in four groups: 19 European economies, three Balkan economies (Serbia, Montenegro, North Macedonia), the Pacific Alliance (Colombia, Chile, Mexico, Peru) and two other Latin American economies (Uruguay, the Dominican Republic). One pooled model serves every economy. This revision refocuses the proposal on that forecaster and on post-hoc economic readings of it. The release-stability certificate of [r15](research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r15.md), its pillars P4 to P7 and hypotheses H4 to H7 are retired and remain background. The Hamiltonian structure no longer enters the predictor: it is a post-hoc lens on observable labour-market cycles. Revision r17 replaces the attention encoder and the ridge skip of [r16](research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r16.md) with the core and the autoregressive highway of LSTNet, after a pooled LSTNet comparator and an architecture factorial in the development folds; it adds that comparator, withdraws a margin set after seeing development results, corrects the Goodwin plane and the coverage claim, and lists the development re-runs owed before the test. Revision r18 reports those re-runs, restates H8 and H9 from them, keeps the data-driven seasonal start after a run without it, and freezes the configuration for the held-out test. Revision r19 shortens the statement of H9 without changing its content. Revision r20 takes every development interval from one seeded results file, states that only the country bootstrap supports the H9 gain in development, aligns the research question with H8, and adds the exploratory H14, a relaxation and circulation reading of the labour-market flows. Revision r21 corrects the evidence verified after the r20 review and adds the checks of the phase planes against the smoothing. Revision r22 retitles the proposal so that exact Shapley values explain the forecaster while the port-Hamiltonian split reads observable labour-market cycles beside it, and qualifies the abstract accordingly. Revision r23 shortens the title to the 10 to 13 words of the manuscript's title contract, property first: the forecaster is a seasonal autoregressive–neural hybrid in the sense of LSTNet, a linear highway joined to a neural core, and not a physics-informed hybrid; the port-Hamiltonian split stays outside the predictor. It also names the economies of the flow lens and the terms of the variance split exactly. Revision r24 replaces "Cross-Regional" by "Pooled" in the title, because no model transfers to a region left out of training; it corrects the abstract's account of the planes, restates the third direct cause and its effect so that cycle readings no longer ground the forecaster's attributions, reserves "dissipation" for the symmetric part $R$ and calls the spectral gap of the flow chain its relaxation rate, and states that the country embedding receives no four-quarter attribution. Revision r25 keeps "Port-Hamiltonian" in the title, by the operator's choice, as the name of the $J-R$ reading of the phase planes, which holds outright for the wage-share plane under Ec. 8 and for every plane only without overlapping averages; it moves the two figures that lacked a results file into one, corrects the account of the zero start and of the four-quarter attribution, separates H13 from any multiplicity correction and cuts the keywords to five.

## Research question and provisional contribution

**Question.** Can one pooled seasonal autoregressive–neural hybrid forecast unemployment changes across heterogeneous European and Latin American economies as accurately as per-country models at one quarter and more accurately at three and four quarters, while yielding country comparisons, exact Shapley explanations of its forecasts and calibrated intervals, beside port-Hamiltonian readings of observable labour-market cycles that do not depend on the forecaster?

**General objective.** Develop and evaluate a pooled seasonal autoregressive–neural hybrid with country seasonality learned inside the model, explain its forecasts with exact group Shapley attributions, read the observable labour-market cycles beside it with damped phase planes, quantify its uncertainty with group-conditional conformal intervals, and test it once on targets from 2023 onward that no design decision has used.

**Proposed contribution.** The combination of four elements, each measured against comparable alternatives. A pooled autoregressive–neural hybrid takes from LSTNet the join of a linear highway on the last four unemployment rates with a convolutional and recurrent core, here with a skip recurrence four quarters apart over an eight-quarter window with missing-input masks, and adds country and group embeddings and a seasonal term whose country profiles shrink toward their group and start from the training data. Exact group Shapley values use the network's own masks, so no surrogate model is needed. Phase planes of observable pairs are summarized by their invariant eigenvalues and read as port-Hamiltonian only where the symmetric part is positive semidefinite. Conformal prediction intervals are calibrated by horizon and group on earlier folds only. A two-by-two architecture factorial, crossing the attention encoder or the LSTNet core with a ridge skip or the highway, shows which component carries the gain at each horizon.

**Working abstract.** Unemployment forecasters for emerging and advanced economies are usually built country by country, on short, seasonal and break-prone series. We pool 28 economies in one seasonal autoregressive–neural hybrid, which adds country and group embeddings and an in-model seasonal term to LSTNet's linear highway and neural core, and predict the change in the unemployment rate one to four quarters ahead. The network learns country seasonal profiles that shrink toward their regional group; starting them from the training data changes the average error by at most 0.020, a loss at two quarters that the country bootstrap separates from zero, and keeps the profiles stable across seeds; in the most seasonal economies, among them Colombia and Peru, it lowers the one-quarter error by 0.039, a gain that only the country bootstrap separates from zero. In rolling-origin development folds from 2012 to 2022, the hybrid beats per-country local linear models and pooled ridge regressions at three and four quarters, is within sampling error of per-country SARIMA at one quarter, and beats a pooled LSTNet without embeddings or seasonal term at one quarter but not at two to four quarters, where the LSTNet is ahead by 0.010 to 0.032. An architecture factorial shows that the long-horizon gain comes from replacing a ridge skip on the whole input window by an autoregressive highway on the last four rates, after which the neural term, the core with the embeddings, carries almost all the four-quarter forecast variance. Exact group Shapley values explain its forecasts: from one to four quarters, unemployment by education receives 19% to 22% of the attribution, labour-market flows 18% to 23%, and country identity 22% falling to 0%. Fitted on the observables, independently of the forecaster, phase planes of unemployment against the long-term share, vacancies and informality, and of the employment rate against the wage share, rotate counterclockwise, and the rotation is not produced by the smoothing; their decay is no larger than each series' own mean reversion. Their symmetric part, which must be positive semidefinite for a port-Hamiltonian reading, is so for the wage-share plane under four-quarter moving averages and in 85% to 100% of bootstrap draws for every plane without overlapping averages; with calendar-year means all four planes remain spirals, while on unsmoothed quarterly values only the long-term-share plane does. The conservative Goodwin cycle is rejected, and the cycles do not explain the forecast errors. An exploratory analogue, found after the development runs, reads the flows' transition chain by its relaxation rate and circulation and suggests that the network relies less on labour-market flows in European and Balkan economies whose transition chain returns faster to its stationary state, a difference between economies, and within each economy less in quarters of stronger circulation. Group-conditional conformal intervals with a 90% target covered between 88% and 94% of development outcomes by group with pandemic targets excluded from the scoring, and between 80% and 92% with them. No version transfers to a region left out of training. A single held-out evaluation on targets from 2023 onward tests these claims.

**Keywords.** Unemployment forecasting; Shapley values; LSTNet; labour-market flows; conformal prediction.

## Problem tree

- **Central problem.** Inaccurate and non-comparable one- to four-quarter unemployment forecasts across European and Latin American economies with short, seasonal and break-prone series.
  - **DC1.** Short national series with survey breaks leave per-country models with few training windows at longer horizons.
  - **DC2.** Pooled networks under-learn strong country-specific seasonality when their seasonal parameters start from zero.
  - **DC3.** Black-box forecasts carry only approximate attributions, readings of observable labour-market cycles rest on untested dissipation conditions, and seed or dropout spreads leave forecast uncertainty uncalibrated.
- **EF1 (DC1, DC2).** Errors at longer horizons and in Latin American economies prevent a single regional forecasting model.
- **EF2 (DC3).** Country comparisons of the forecasts rest on approximate attributions without a reliable error margin, and cycle readings carry a port-Hamiltonian label their data may not support.

## Pillars and hypotheses

Identifiers continue after the retired P4 to P7 and H4 to H7. H8 and H13 are confirmatory forecast claims, each tested once on targets from 2023 onward: H8 at the 5% level as an intersection-union test of its contrasts, and H13 as a deterministic check of the coverage range, which has no p-value and so enters no multiplicity correction. H9, H10 and H12 are descriptive. H11 and H14 are exploratory. H8 and H9 were restated in r18 from the development re-runs, before any target from 2023 onward was built. The five economies of H9 and the readings of H14 were selected on development data and are reported as such.

**P8 — A pooled hybrid with in-model seasonality.** One network for all economies, with LSTNet's autoregressive highway and convolutional-recurrent core, country and group embeddings, country seasonal profiles shrunk toward the group and started from the data, a loss scaled by each country's seasonal-naive error and downweighted pandemic targets.

**H8.** On targets from 2023 onward, the upper 95% bound of the paired absolute-error difference is below zero against per-country local linear models and against both pooled ridge regressions at three and four quarters, and against a pooled LSTNet at one quarter.

**Refutation.** Failure of any of the three contrasts, under either the quarter or the country bootstrap, refutes the claim. Because the claim needs every contrast to hold, it is an intersection-union test and needs no correction across its contrasts. The contrast with per-country SARIMA at one quarter is reported with its two-sided interval and carries no claim: the margin $\delta=0.020$ of r16 was set after seeing development results and is withdrawn.

**H9.** Against a zero start, starting the seasonal profiles from the training data keeps every fold's lowest seed-pair profile correlation at or above 0.9 and lowers the one-quarter absolute error, with an upper 95% bound below zero, in the five economies with the largest seasonal amplitude in fold 2022.

**Refutation.** A fold with a lower correlation, or an upper bound at or above zero on the targets from 2023 onward, refutes the claim. The five are Finland, Colombia, Türkiye, Peru and Serbia, chosen on development data; with the eight largest amplitudes the development gain vanishes.

**P9 — Post-hoc economic lenses.** Exact group Shapley values over nine input groups, damped phase-plane cycles of observable pairs fitted outside the network, and a relaxation and circulation reading of the labour-market flows.

**H10.** For the planes of unemployment against the long-term share, vacancies and informality, and of the employment rate against the wage share, the dynamics fitted through 2022 form a stable spiral, rotate one way in at least two thirds of the economies and decay with an interval excluding zero.

**Refutation.** A real eigenvalue pair, a rotation share below two thirds or a decay interval that contains zero refutes the claim for that plane. A decay above zero also rejects a conservative Goodwin cycle.

**H11 (exploratory).** In European economies, the four-quarter change of unemployment implied by the Goodwin and Beveridge cycles, fitted only on data before each evaluation year, correlates positively with the hybrid's four-quarter error.

**Refutation.** A country-bootstrap interval that contains zero leaves the reading unsupported.

**H12.** The learned country seasonal profiles agree with a correlation of at least 0.9 across seeds and between the model trained through 2022 and the model trained through 2019.

**Refutation.** A correlation below 0.9 refutes the use of the profiles for country comparison.

**H14 (exploratory).** In European and Balkan economies, the flows' share of the network's one-quarter attribution falls with the relaxation rate of the employment, unemployment and inactivity transition chain across economies, and with the strength of its circulation within each economy.

**Refutation.** A country-bootstrap interval that contains zero for the pooled relaxation correlation or for the within-economy circulation correlation leaves the reading unsupported.

**P10 — Calibrated uncertainty and honest evaluation.** Group-conditional conformal intervals, rolling-origin development folds, group-out checks and a single held-out test.

**H13.** On targets from 2023 onward, 90% conformal intervals calibrated by horizon and group, with pandemic residuals kept in the calibration set, cover between 85% and 95% of outcomes in each of the four groups.

**Refutation.** Coverage outside that range in any group refutes the claim.

**Declared boundary.** The hybrid does not transfer to a group it has not seen in training; this is a limitation, not a hypothesis.

## Model

**Target.** For economy $c$, origin quarter $o$ and horizon $h\in\{1,2,3,4\}$, the forecast target is the change in the unemployment rate,

$$
y_{c,o,h}=u_{c,o+h}-u_{c,o},
\tag{1}
$$

admissible only when no survey break lies in $(o,o+h]$. During development every target satisfies $o+h<$ 2023 Q1.

**Hybrid forecaster.** Let $\tilde X_{c,o}$ be the eight-quarter input window, standardized on the training fold, with missing entries set to zero and their masks appended, and let $\tilde u_{c,o}\in\mathbb{R}^{4}$ hold its last four standardized unemployment rates. The forecast is

$$
\begin{aligned}
\hat y_{c,o,h}&=a_h^{\top}\tilde u_{c,o}+v_h^{\top}\big[\operatorname{Core}(\tilde X_{c,o});\,e_c;\,\varepsilon_{g(c)}\big]+b_h+S_{c,q(o+h)}-S_{c,q(o)},\\
\operatorname{Core}(\tilde X)&=\big[\operatorname{GRU}(C_{1},\dots,C_{8});\,\operatorname{GRU}'(C_{1},C_{5});\,\dots;\,\operatorname{GRU}'(C_{4},C_{8})\big],\qquad C=\operatorname{ReLU}\big(\operatorname{Conv}_{3}(\tilde X)\big),
\end{aligned}
\tag{2}
$$

where $a_h^{\top}\tilde u_{c,o}$ is the autoregressive highway of LSTNet (Lai et al., 2018, SIGIR), $\operatorname{Conv}_{3}$ a convolution of width three over quarters with 32 channels and same padding, $\operatorname{GRU}$ a recurrent layer over the eight convolved states read at its last state, and $\operatorname{GRU}'$ a skip recurrence over states four quarters apart, one sequence for each quarter of the year; both have 32 units and dropout 0.2. $e_c$ and $\varepsilon_{g(c)}$ are country and group embeddings, $g(c)$ is the group of $c$ and $q(\cdot)$ the quarter of the year. The head $v_h$ starts at zero. The seasonal term vanishes at $h=4$. The architecture baseline is the r16 hybrid, which replaces the highway by a linear skip on the flattened window, origin season and country indicator warm-started from ridge, and the core by a one-layer attention encoder whose last state is read.

**Seasonal levels.** Each economy's four season levels are its group pattern plus a deviation,

$$
S_{c,\cdot}=G_{g(c),\cdot}+D_{c,\cdot}.
\tag{3}
$$

**Data-driven start.** Let $\phi_i$ stack a constant, the flattened window, the origin season and the country indicator of training sample $i$, $w_1^{(0)}$ the one-quarter ridge solution on the training fold, used only for this start, and $r_i=y_{i,1}-w_1^{(0)\top}\phi_i$ its residual, and $\bar m_{c,q}$ its mean over the training samples of $c$ whose target falls in quarter $q$; a quarter with fewer than two samples starts at zero. With $\tilde m_{c,q}=\bar m_{c,q}-\frac14\sum_{q'}\bar m_{c,q'}$, the level and the starting parameters are

$$
\ell_{c,q}=\sum_{q'\leq q}\tilde m_{c,q'}-\frac14\sum_{p=1}^{4}\sum_{q'\leq p}\tilde m_{c,q'},\qquad G^{(0)}_{g}=\frac{1}{|g|}\sum_{c\in g}\ell_{c},\qquad D^{(0)}_{c}=\ell_{c}-G^{(0)}_{g(c)}.
\tag{4}
$$

Removing the drift makes one year of seasonal changes return to its start; only training labels enter.

**Loss.** With mask $m_{i,h}$ for an observed target, the seasonal-naive root mean squared error $\sigma_c$ of economy $c$ on the training labels (floor 0.1 percentage points), its normalized weight $\tilde\sigma_c^{-2}=\sigma_c^{-2}\big/\big(\frac1n\sum_{j}\sigma_{c(j)}^{-2}\big)$, country embeddings $E$ and the pandemic weight $\omega_{i,h}$,

$$
\mathcal L=\frac{\sum_{i}\tilde\sigma_{c(i)}^{-2}\sum_{h}\omega_{i,h}\,m_{i,h}\big(\hat y_{i,h}-y_{i,h}\big)^{2}}{\sum_{i,h}m_{i,h}}+0.01\,\overline{E^{2}}+0.1\,\overline{D^{2}}+0.01\,\overline{G^{2}},
\tag{5}
$$

where a bar denotes the mean of the squared entries. Training uses AdamW with learning rate 0.005 and weight decay 0.01; the epoch count is chosen on the year before each fold and the model is then refitted.

**Pandemic weight.** Targets dated in the flagged quarters 2020 Q2 to 2021 Q1 keep their place in training with a reduced weight, and the pandemic flag stays an input:

$$
\omega_{i,h}=\begin{cases}\kappa^{-2}, & o_i+h\in\mathcal C,\\ 1, & \text{otherwise},\end{cases}\qquad \kappa^{2}=\frac{\operatorname{mean}_{\mathcal C}\big(e^{\mathrm{sn}}/\sigma_c\big)^{2}}{\operatorname{mean}_{\neg\mathcal C}\big(e^{\mathrm{sn}}/\sigma_c\big)^{2}},
\tag{6}
$$

where $\mathcal C$ is the flagged set and $e^{\mathrm{sn}}$ the seasonal-naive error of a training cell. Lenza and Primiceri (2022, Journal of Applied Econometrics) scale pandemic volatility rather than drop observations, because dropping them understates uncertainty.

## Post-hoc lenses

**Exact group attribution.** The inputs form nine groups $N$: own unemployment history, youth and prime-age unemployment, participation and employment, the long-term share, education composition, unemployment by education, labour-market flows, regime flags and country identity. A coalition $S\subseteq N$ keeps its groups and marks the others as missing through the network's own masks; without country identity the economy is unknown. With $v(S)$ the resulting forecast,

$$
\varphi_j=\sum_{S\subseteq N\setminus\{j\}}\frac{|S|!\,(|N|-|S|-1)!}{|N|!}\big(v(S\cup\{j\})-v(S)\big),\qquad \sum_{j\in N}\varphi_j=v(N)-v(\emptyset).
\tag{7}
$$

**Phase planes.** For a pair of observables, let $z_{c,k}$ be their four-quarter moving averages standardized within economy $c$. The pooled fit and its reading are

$$
z_{c,k+1}-z_{c,k}=A\,z_{c,k}+\eta_{c,k},\qquad \lambda(A)=-\delta\pm i\,\omega,\qquad J=\tfrac12\big(A-A^{\top}\big),\quad R=-\tfrac12\big(A+A^{\top}\big),
\tag{8}
$$

where $\delta$ is the decay, $\omega$ the frequency, $2\pi/\omega$ the period in quarters and the sign of $(A_{21}-A_{12})/2$ the direction of rotation. The fit is read as a quarterly Euler step, so stability also requires every eigenvalue of $I+A$ inside the unit circle. The split $A=J-R$ is port-Hamiltonian with energy $\frac12\lVert z\rVert^{2}$ only when $R$ is positive semidefinite. A quadratic Lyapunov energy would make any stable $A$ dissipative by construction and is not used, because its dissipation would come from the chosen energy rather than from the data.

**Cycle-implied change.** With $A$ fitted only on quarters before the evaluation year, $s_u$ the within-economy scale of the unemployment coordinate and $e_1$ its unit vector, the $h$-quarter change of unemployment implied by the cycle at origin $o$ is

$$
\Delta\hat u^{(h)}_{c,o}=s_u\,e_1^{\top}\big((I+A)^{h}-I\big)z_{c,o}.
\tag{9}
$$

H11 correlates this quantity with the hybrid's error $y_{c,o,h}-\hat y_{c,o,h}$.

**Flow lens.** For an economy and origin with linked transition rates, let $P$ be the quarterly transition matrix between employment, unemployment and inactivity, with entries $p_{ab}$. Its circulation is the cycle affinity $\chi=\ln\big(p_{EU}\,p_{UI}\,p_{IE}\big/p_{EI}\,p_{IU}\,p_{UE}\big)$, zero under detailed balance, the skew, rotation-like part; its relaxation rate is the spectral gap $\gamma=1-|\lambda_2(P)|$, the speed of return to the stationary state, the damping-like part. H14 correlates $\gamma$ and $|\chi|$ with the flows' share $|\varphi_{\mathrm{flows}}|\big/\sum_{j}|\varphi_j|$ of the one-quarter attribution of Ec. 7, pooled, across the economy means and after removing each economy's mean.

## Data and evaluation

**Panel.** ILOSTAT quarterly series from 2000 Q1 where available: Chile and Montenegro start in 2010, Serbia in 2008 and Türkiye in 2006. Inputs are the rates for ages 15 and over, 15 to 24 and 25 and over, participation and employment, the long-term share, education shares and unemployment by education, a break flag and the pandemic flag. Linked employment, unemployment and inactivity transition rates enter for the 22 European and Balkan economies that publish them and are masked as missing for the six Latin American economies. Up to 2022 the panel holds 2,245 windows and 8,523 target cells (datasets/mixed-panel/Results/checks.md).

**Development.** Rolling-origin folds for each year from 2012 to 2022. Each fold trains on targets dated before it, chooses the ridge penalty and the epoch count on the preceding year with separate labels, refits, and scores targets dated in the fold year. Three seeds, 801 to 803. Group-out runs remove one group's training targets. Targets from 2023 onward have never been built.

**Comparators.** Persistence, seasonal naive, a per-country local linear model, per-country SARIMA regression at one quarter, pooled ridge regression with country effects and with country seasonal effects, a pooled LSTNet with the same windows, folds and scaled loss but no embeddings or seasonal term, and the architecture factorial: the attention encoder or the LSTNet core, crossed with the ridge skip or the highway, each with embeddings, the seasonal term started from the data and the scaled loss.

**Intervals.** For horizon $h$ and group $g$, with the absolute errors of earlier folds sorted increasingly as $|e|_{(1)}\leq\dots\leq|e|_{(n)}$ and $\alpha=0.1$,

$$
\hat y\pm\hat q_{h,g},\qquad \hat q_{h,g}=|e|_{(\lceil (n+1)(1-\alpha)\rceil)},
\tag{10}
$$

falling back to the horizon alone when the group has fewer than 20 earlier errors. Pandemic residuals stay in the calibration set.

**Contrasts.** For a comparator $b$ and horizon $h$ over common cells,

$$
\Delta_h=\operatorname{mean}\big(|y-\hat y|-|y-\hat y^{\,b}|\big),\qquad U_{0.95}(\Delta_h)<0\ \text{(superiority)},
\tag{11}
$$

with 95% intervals from 2,000 bootstrap draws over target quarters and, separately, over economies, each contrast with its own generator seeded at zero; a claim holds only under both. Contrasts that carry no claim, such as per-country SARIMA at one quarter and the pooled LSTNet at two to four quarters, are reported with two-sided intervals. H13 is a deterministic check of the coverage range with no p-value, so no multiplicity correction joins it to H8. Main scores exclude targets dated 2020 to 2021, which form a separate pandemic stress table.

**Held-out test.** The model, its hyperparameters, the pandemic rule (Ec. 6) and the scoring rules (Ec. 10, Ec. 11) are frozen at this revision, after the development re-runs, and before any target from 2023 onward is built. The test covers about 13 to 14 target quarters for the 28 economies, scored once.

## Evidence and boundaries

**Development results.** These numbers come from the development folds 2012 to 2022, without pandemic targets, and are not a test; they are the re-runs R1 to R8 of r17 on the declared configuration, pandemic weight included. Mean absolute errors of the hybrid are 0.428, 0.585, 0.659 and 0.687 percentage points at one to four quarters, averaged over seeds. Against the per-country local linear model the paired differences are $-0.002$ $[-0.024,+0.020]$, $-0.041$ $[-0.081,-0.003]$, $-0.103$ and $-0.258$; the last two have intervals below zero under both bootstraps, while at two quarters the country interval $[-0.101,+0.002]$ contains zero. Against both pooled ridge regressions they are $-0.035$ to $-0.037$ at one quarter, $-0.022$ to $-0.024$ at two, $-0.095$ to $-0.097$ at three and $-0.170$ at four, the last two with intervals below zero under both bootstraps. Against per-country SARIMA at one quarter the difference is $-0.008$ $[-0.045,+0.027]$. Against the pooled LSTNet it is $-0.025$ $[-0.046,-0.004]$ at one quarter, with country interval $[-0.050,-0.003]$, and $+0.010$, $+0.032$ and $+0.026$ at two to four quarters; at three quarters the quarter interval $[+0.004,+0.064]$ lies above zero. Against the r16 hybrid it is $+0.019$ $[-0.000,+0.036]$ at one quarter, with country interval $[+0.001,+0.041]$, and $-0.104$ $[-0.171,-0.038]$ at four.

**Architecture factorial.** Mean absolute errors at one and four quarters, same folds, seeds, embeddings, seasonal start and loss, without the pandemic weight:

| core | linear term | one quarter | four quarters |
|---|---|---|---|
| attention | ridge skip (r16) | 0.409 | 0.791 |
| LSTNet | ridge skip | 0.428 | 0.787 |
| attention | highway | 0.437 | 0.728 |
| LSTNet | highway (r17, r18) | 0.428 | 0.679 |
| pooled LSTNet, no embeddings or seasonal term | highway | 0.453 | 0.661 |

Changing the core alone leaves the four-quarter error unchanged ($-0.004$). Replacing the ridge skip by the highway lowers it by $-0.063$ $[-0.121,-0.003]$ with the attention encoder and by $-0.108$ $[-0.154,-0.063]$ with the LSTNet core, with quarter-bootstrap intervals; inside the LSTNet core the highway leaves the one- and two-quarter errors unchanged ($+0.000$, $-0.009$) and lowers the three-quarter error by $-0.044$ $[-0.082,-0.008]$. Changing both, the r17 hybrid lowers the four-quarter error of the r16 hybrid by $-0.112$ $[-0.169,-0.053]$ and is better in 23 of 28 economies. At one quarter every alternative is worse than the r16 hybrid by 0.018 to 0.044, and the pooled LSTNet without seasonal term is the worst. With the pandemic folds the four-quarter gain of the r17 hybrid over r16 is $-0.087$. The r16 hybrid was chosen before these runs; the r17 architecture was chosen after them, on development data only, and this selection is part of the record.

**Earlier measurements on the r16 hybrid.** The data-driven seasonal start lowered the one-quarter error by $-0.031$ $[-0.045,-0.018]$, from 0.558 to 0.321 in Colombia and from 0.437 to 0.315 in Peru, and raised it from 0.419 to 0.522 in the Dominican Republic, whose series is short and broken in 2015. Unemployment by education received 22% to 28% of the exact group attribution from one to four quarters, youth and prime-age unemployment 16% to 20%, flows 15% and country identity 23% falling to 5%. Group-conditional conformal intervals covered 93.7% of outcomes, with group coverage between 0.88 and 0.94 and mean width 3.02 percentage points. At one quarter the seasonal term carried 35% of the forecast variance and the deep term 3%; at four quarters the deep term carried 22%. The Goodwin and Beveridge implied changes correlated with the four-quarter error at $+0.16$ $[+0.01,+0.28]$ and $+0.17$ $[+0.01,+0.33]$; adding them linearly barely changed the error. In fold 2022 the pandemic weight lowered the four-quarter error by $-0.046$ $[-0.075,-0.021]$ against full weight, while excluding every 2020 to 2021 target raised it by $+0.189$. The re-runs below replace them for the declared configuration.

**Re-runs on the declared configuration.** In folds 2021 and 2022 the pandemic weight changed the error against full weight by $-0.018$ at one quarter in 2021, with intervals below zero under both bootstraps, and by amounts within sampling error otherwise; against excluding every 2020 to 2021 target it lowered the four-quarter error of fold 2022 by $-0.255$, with country interval $[-0.476,-0.047]$ while the quarter interval contains zero. The data start changed the average error against a zero start by $-0.001$ $[-0.012,+0.011]$, $+0.020$, $+0.017$ and $+0.015$ at one to four quarters; at two quarters the country interval $[+0.004,+0.037]$ lies above zero. In the five most seasonal economies it lowered the one-quarter error by $-0.039$, with country interval $[-0.057,-0.015]$; the upper end of the quarter interval lies at zero, between $-0.003$ and $+0.003$ over bootstrap seeds 0 to 7 (datasets/mixed-panel/Results/checks.md, C6), so in development only the country bootstrap supports this part of H9: Colombia $-0.056$, Türkiye $-0.057$, Serbia $-0.058$ and Peru $-0.033$, while Finland gained nothing. With a zero start the lowest seed-pair correlation of the profiles fell to 0.899 in fold 2022, where two of the three seeds learned seasonal amplitudes of 0.60 to 0.67 percentage points in the five most seasonal economies, against 1.14 to 1.94 with the data start (datasets/mixed-panel/Results/checks.md, C7), against at least 0.961 in every fold with the data start. The profiles correlate at 0.998 across seeds in fold 2022 and at 0.995 between the models trained through 2019 and through 2022. Exact group attribution gives unemployment by education 19% to 22% of the absolute Shapley mass from one to four quarters, flows 18% to 23%, education composition 13% to 17% and country identity 22% falling to 0%. At four quarters the share of the attribution received by country identity rounds to 0% in every group, so at that horizon, where the seasonal term is zero as well, differences between economies come from their inputs and from the group embedding, which stays in every coalition. Of the variance of the seed-mean forecast, whose one-quarter error is 0.412 against 0.428 averaged over seeds, the seasonal term carries 76% at one quarter, the neural term, the core with the embeddings, 22% and the highway 3%; at four quarters, where the seasonal term is zero by Ec. 2, the neural term carries 99% and the highway never more than 7%. Conformal intervals by horizon and group covered 91.5% of outcomes without pandemic targets in the scoring, with group coverage between 0.88 and 0.94 and mean width 2.68 percentage points, and 87.9% with them, with groups between 0.80 and 0.92; calibrated by horizon only, they covered 67% in the Balkans. The seed range covered 26% and Monte Carlo dropout of the core 50%. The cycle-implied changes of Ec. 9 correlated with the hybrid's errors at $-0.15$ to $+0.09$ across the four planes at one and four quarters, every country-bootstrap interval containing zero, and adding them raised the error: H11 is not supported in development.

**Flow lens.** Over 169 origins in 22 European and Balkan economies, without pandemic folds, the flows' share of the one-quarter attribution correlates with the relaxation rate $\gamma$ at $-0.42$, with country-bootstrap interval $[-0.58,-0.18]$; the correlation lies entirely between economies, $-0.76$ across the 22 economy means and $+0.03$ $[-0.16,+0.23]$ within economies. With the circulation $|\chi|$ the correlation is $-0.11$ $[-0.30,+0.07]$ pooled and $-0.21$ $[-0.37,-0.04]$ within economies, with the pooled sign in 15 of 19 economies. With the seasonal levels started at zero these two values are $-0.34$ and $-0.25$; on the r16 hybrid neither interval excludes zero. These readings were found after the re-runs, among several tested, and are exploratory.

**Cycles.** All four planes are stable spirals with eigenvalues $-0.042\pm0.089i$ for the long-term share, $-0.022\pm0.045i$ for vacancies, $-0.023\pm0.068i$ for the wage share and $-0.054\pm0.075i$ for informality. They rotate counterclockwise in 24 of 26, 14 of 19, 21 of 21 and 6 of 6 economies. With the four-quarter moving averages of Ec. 8 the symmetric part is positive definite for the wage-share plane, positive semidefinite in 77% of country-bootstrap draws for informality, and indefinite for the long-term-share and vacancy planes, which therefore are not read as port-Hamiltonian under Ec. 8. The overlapping averages cause this indefiniteness: with non-overlapping calendar-year means, one step per year, all four planes remain stable spirals rotating the same way and $R$ is positive semidefinite in 97%, 85%, 100% and 93% of draws; on quarterly values minus each economy's quarter-of-year means, without smoothing, it is positive semidefinite in 100%, 96%, 100% and 100% of draws, the rotation keeps its sign, and only the long-term-share plane keeps complex eigenvalues. The rotation is not produced by the smoothing: shifting one series against the other within each economy by at least two years, which keeps each series' own averaging, gives rotations within $[-0.031,+0.029]$ in 95% of 500 draws for the first three planes, against the observed $+0.110$, $+0.080$ and $+0.068$, and 2.6% of draws reach the informality rotation of $+0.082$. The planes do not depend on the forecaster. Unemployment leads informality by about four quarters. With calendar-year means the vacancy plane rotates the pooled way in only 11 of 19 economies, and on unsmoothed quarterly values in 12 of 19. The decay is not larger than each series' own mean reversion: the shifted surrogates decay at 0.052 to 0.057, 0.065 to 0.073, 0.039 to 0.042 and 0.077 to 0.126 in 95% of draws, against the observed 0.042, 0.022, 0.023 and 0.054, so the rotation, not the decay, is the joint feature of each pair.

**Boundaries.** Shapley values can assign importance to features that are irrelevant to the prediction (arXiv 2302.08160); exact computation removes estimation error, not that objection, so the attributions are read as a post-hoc account of the forecasts, not as causal effects. No learned model transfers to an unseen group: with a group's training targets removed, the declared hybrid trails persistence on that group at one and four quarters by $+0.171$ and $+0.347$ for Europe, $+0.041$ and $+0.525$ for the Balkans, $+0.125$ and $+0.871$ for the Pacific Alliance and $+0.040$ and $+0.015$ for the other Latin American economies; its point estimate never beats persistence there, although for the Balkans and the other Latin American economies at least one interval contains zero. Learned country graphs inside the network, by attention or by a port-Hamiltonian coupling, add no accuracy and are not identifiable across seeds. The pandemic rule rests on one clean fold. The cycle readings are descriptive and claim no causal mechanism.

## Development re-runs

The re-runs R1 to R8 of r17 ran on the folds 2012 to 2022 with seeds 801 to 803 and the inner epoch selection and refit of the development protocol; no target dated 2023 or later was built. Their results replace the r16 numbers in the evidence above. Two choices followed from them and are recorded as development selections: H8 dropped the two-quarter contrast against the local linear model, whose country-bootstrap interval contains zero, and H9 moved from an average gain to the stability of the profiles and the gain in the most seasonal economies. A configuration with the seasonal levels started at zero was also run through R1 to R8; it lowered the two-quarter error by 0.020 but broke the profile stability of H12 in one fold and raised the one-quarter error in Colombia, Türkiye, Serbia and Peru, and was not adopted. The identity-swap check listed under R5 was not run. The checks owed by the r20 review, namely the panel size, the highway inside each core, both error summaries, the eigenvalues of $R$ under three treatments of the season and the smoothing surrogates, were run after r20 on development data only and are in datasets/mixed-panel/Results/checks.md; its attention-encoder interval differs by 0.001 from datasets/mixed-panel/Results/arch.md, which drew all contrasts from one random stream. H14 was added in r20 after the re-runs, from datasets/mixed-panel/Results/dissipation.md. Every interval of the re-runs quoted here comes from their seeded summary (datasets/mixed-panel/Results/final.md); r18 and r19 had taken them from runs that shared one random stream, whose ends moved by up to 0.003. With this revision the configuration of Ec. 2 to Ec. 6 and the scoring rules of Ec. 10 and Ec. 11 are frozen for the held-out test.
