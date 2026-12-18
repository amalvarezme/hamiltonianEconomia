# A Pooled Seasonal Hybrid for Unemployment Forecasting across European and Latin American Economies, with Port-Hamiltonian Cycle Lenses

**Proposal constellation:** [View the proposal in the SOTA atlas](research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r16.graph.html).

**Scope.** Quarterly forecasting of the harmonized ILOSTAT unemployment rate, ages 15 and over, one to four quarters ahead, for 28 economies in four groups: 19 European economies, three Balkan economies (Serbia, Montenegro, North Macedonia), the Pacific Alliance (Colombia, Chile, Mexico, Peru) and two other Latin American economies (Uruguay, the Dominican Republic). One pooled model serves every economy. This revision refocuses the proposal on that forecaster and on post-hoc economic readings of it. The release-stability certificate of [r15](research-concept-hamiltonian-informed-neural-forecasting-of-unemployment-r15.md), its pillars P4 to P7 and hypotheses H4 to H7 are retired and remain background. The Hamiltonian structure no longer enters the predictor: it is a post-hoc lens on observable labour-market cycles.

## Research question and provisional contribution

**Question.** Can one pooled hybrid network forecast unemployment changes across heterogeneous European and Latin American economies as accurately as per-country models at one quarter and more accurately at two to four quarters, while yielding country comparisons, economic cycle readings and calibrated intervals?

**General objective.** Develop and evaluate a pooled hybrid forecaster with country seasonality learned inside the model, explain it with exact group attributions and damped phase-plane cycles, quantify its uncertainty with group-conditional conformal intervals, and test it once on targets from 2023 onward that no design decision has used.

**Proposed contribution.** The combination of four elements, each measured against comparable alternatives. A pooled hybrid joins a linear skip warm-started from ridge regression, an attention encoder over an eight-quarter window with missing-input masks, country and group embeddings, and a seasonal term whose country profiles shrink toward their group and start from the training data. Exact group Shapley values use the network's own masks, so no surrogate model is needed. Phase planes of observable pairs are summarized by their invariant eigenvalues and read as port-Hamiltonian only where the symmetric part is positive semidefinite. Conformal intervals are calibrated by horizon and group on earlier folds only.

**Working abstract.** Unemployment forecasters for emerging and advanced economies are usually built country by country, on short, seasonal and break-prone series. We pool 28 economies in one hybrid network and predict the change in the unemployment rate one to four quarters ahead. The network learns country seasonal profiles that shrink toward their regional group; starting them from the training data closes most of the gap for Colombia and Peru. In rolling-origin development folds from 2012 to 2022, the hybrid matches per-country SARIMA at one quarter and beats per-country local linear models and pooled ridge regressions at two to four quarters. Exact Shapley values attribute its forecasts to groups of inputs by horizon and region. Phase planes of unemployment against the long-term share, vacancies, the wage share and informality are damped counterclockwise spirals; the conservative Goodwin cycle is rejected. Group-conditional conformal intervals reach their nominal coverage in every region. A single held-out evaluation on targets from 2023 onward tests these claims.

**Keywords.** Unemployment forecasting; pooled neural networks; seasonality; Latin America; Shapley values; port-Hamiltonian systems; conformal prediction.

## Problem tree

- **Central problem.** Inaccurate and non-comparable one- to four-quarter unemployment forecasts across European and Latin American economies with short, seasonal and break-prone series.
  - **DC1.** Short national series with survey breaks leave per-country models with few training windows at longer horizons.
  - **DC2.** Pooled networks under-learn strong country-specific seasonality when their seasonal parameters start from zero.
  - **DC3.** Black-box attributions stay disconnected from economic cycle theory, and seed or dropout spreads leave forecast uncertainty uncalibrated.
- **EF1 (DC1, DC2).** Errors at longer horizons and in Latin American economies prevent a single regional forecasting model.
- **EF2 (DC3).** Country comparisons and policy readings of the forecasts lack economic grounding and a reliable error margin.

## Pillars and hypotheses

Identifiers continue after the retired P4 to P7 and H4 to H7. H8, H9 and H13 are confirmatory forecast claims, tested once on targets from 2023 onward with a Holm correction across the three. H10 and H12 are descriptive. H11 is exploratory.

**P8 — A pooled hybrid with in-model seasonality.** One network for all economies, with a linear skip, an attention encoder, country and group embeddings, country seasonal profiles shrunk toward the group and started from the data, a loss scaled by each country's seasonal-naive error and downweighted pandemic targets.

**H8.** On targets from 2023 onward, the upper 95% bound of the paired absolute-error difference is below zero against per-country local linear models at two to four quarters and against pooled ridge at every horizon, and below $\delta=0.020$ points against per-country SARIMA at one quarter.

**Refutation.** Failure of any of the three contrasts, under either the quarter or the country bootstrap, refutes the claim.

**H9.** On the same targets, starting the seasonal profiles from the training data lowers the one-quarter absolute error against a zero start, with an upper 95% bound below zero, and the largest gains occur in the economies with the largest seasonal amplitude.

**Refutation.** An upper bound at or above zero refutes the claim.

**P9 — Post-hoc economic lenses.** Exact group Shapley values over nine input groups, and damped phase-plane cycles of observable pairs fitted outside the network.

**H10.** For each plane of unemployment against the long-term share, vacancies, the wage share and informality, the dynamics fitted through 2022 form a stable spiral, rotate one way in at least two thirds of the economies and decay with a country-cluster interval that excludes zero.

**Refutation.** A real eigenvalue pair, a rotation share below two thirds or a decay interval that contains zero refutes the claim for that plane. A decay above zero also rejects a conservative Goodwin cycle.

**H11 (exploratory).** In European economies, the four-quarter change of unemployment implied by the Goodwin and Beveridge cycles, fitted only on data before each evaluation year, correlates positively with the hybrid's four-quarter error.

**Refutation.** A country-bootstrap interval that contains zero leaves the reading unsupported.

**H12.** The learned country seasonal profiles agree with a correlation of at least 0.9 across seeds and between the model trained through 2022 and the model trained through 2019.

**Refutation.** A correlation below 0.9 refutes the use of the profiles for country comparison.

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

**Hybrid forecaster.** Let $\tilde X_{c,o}$ be the eight-quarter input window, standardized on the training fold, with missing entries set to zero and their masks appended, and let $\phi$ stack a constant, the flattened window, the origin season and the country indicator. The forecast is

$$
\hat y_{c,o,h}=w_h^{\top}\phi(\tilde X_{c,o})+v_h^{\top}\big[\operatorname{Enc}(\tilde X_{c,o});\,e_c;\,\varepsilon_{g(c)}\big]+b_h+S_{c,q(o+h)}-S_{c,q(o)},
\tag{2}
$$

where $w_h$ starts from the ridge solution, $\operatorname{Enc}$ is a one-layer attention encoder whose last state is read, $e_c$ and $\varepsilon_{g(c)}$ are country and group embeddings, $g(c)$ is the group of $c$ and $q(\cdot)$ the quarter of the year. The seasonal term vanishes at $h=4$.

**Seasonal levels.** Each economy's four season levels are its group pattern plus a deviation,

$$
S_{c,\cdot}=G_{g(c),\cdot}+D_{c,\cdot}.
\tag{3}
$$

**Data-driven start.** Let $r_i=y_{i,1}-w_1^{(0)\top}\phi_i$ be the one-quarter residual of the ridge start on training sample $i$, and $\bar m_{c,q}$ its mean over the training samples of $c$ whose target falls in quarter $q$; a quarter with fewer than two samples starts at zero. With $\tilde m_{c,q}=\bar m_{c,q}-\frac14\sum_{q'}\bar m_{c,q'}$, the level and the starting parameters are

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

## Data and evaluation

**Panel.** ILOSTAT quarterly series from 2000 Q1 where available: Chile and Montenegro start in 2010, Serbia in 2008 and Türkiye in 2006. Inputs are the rates for ages 15 and over, 15 to 24 and 25 and over, participation and employment, the long-term share, education shares and unemployment by education, a break flag and the pandemic flag. Linked employment, unemployment and inactivity transition rates enter for the 22 European and Balkan economies that publish them and are masked as missing for the six Latin American economies. Up to 2022 the panel holds 2,245 windows and 8,523 target cells.

**Development.** Rolling-origin folds for each year from 2012 to 2022. Each fold trains on targets dated before it, chooses the ridge penalty and the epoch count on the preceding year with separate labels, refits, and scores targets dated in the fold year. Three seeds, 801 to 803. Group-out runs remove one group's training targets. Targets from 2023 onward have never been built.

**Comparators.** Persistence, seasonal naive, a per-country local linear model, per-country SARIMA regression at one quarter, pooled ridge regression with country effects and with country seasonal effects, and the hybrid without its seasonal term.

**Intervals.** For horizon $h$ and group $g$, with the absolute errors of earlier folds sorted increasingly as $|e|_{(1)}\leq\dots\leq|e|_{(n)}$ and $\alpha=0.1$,

$$
\hat y\pm\hat q_{h,g},\qquad \hat q_{h,g}=|e|_{(\lceil (n+1)(1-\alpha)\rceil)},
\tag{10}
$$

falling back to the horizon alone when the group has fewer than 20 earlier errors. Pandemic residuals stay in the calibration set.

**Contrasts.** For a comparator $b$ and horizon $h$ over common cells,

$$
\Delta_h=\operatorname{mean}\big(|y-\hat y|-|y-\hat y^{\,b}|\big),\qquad U_{0.95}(\Delta_h)<\delta\ \text{(non-inferiority)},\qquad U_{0.95}(\Delta_h)<0\ \text{(superiority)},
\tag{11}
$$

with 95% intervals from 2,000 bootstrap draws over target quarters and, separately, over economies; a claim holds only under both. H8, H9 and H13 share a Holm correction. Main scores exclude targets dated 2020 to 2021, which form a separate pandemic stress table.

**Held-out test.** The model, its hyperparameters, the pandemic rule (Ec. 6) and the scoring rules (Ec. 10, Ec. 11) are frozen before any target from 2023 onward is built. The test covers about 13 to 14 target quarters for the 28 economies, scored once.

## Evidence and boundaries

**Development results.** These numbers come from the development folds 2012 to 2022, without pandemic targets, and are not a test. Mean absolute errors of the hybrid are 0.409, 0.560, 0.686 and 0.791 percentage points at one to four quarters, averaged over seeds. Against the per-country local linear model the paired differences are $-0.019$ $[-0.039,+0.002]$, $-0.065$, $-0.080$ and $-0.159$, the last three with intervals below zero. Against per-country SARIMA at one quarter the difference is $-0.025$ $[-0.060,+0.010]$. Against pooled ridge it lies between $-0.049$ and $-0.070$ at every horizon, all intervals below zero. The data-driven seasonal start lowers the one-quarter error by $-0.031$ $[-0.045,-0.017]$, from 0.558 to 0.321 in Colombia and from 0.437 to 0.315 in Peru, and raises it from 0.419 to 0.522 in the Dominican Republic, whose series is short and broken in 2015.

**Attribution.** At one quarter the seasonal term carries 35% of the forecast variance and the deep term 3%; at four quarters the deep term carries 22%, and removing it raises the error of the seed-averaged forecast from 0.774 to 0.850. Unemployment by education receives 22% to 28% of the attribution from one to four quarters, youth and prime-age unemployment 16% to 20%, flows 15% and country identity 23% falling to 5%. At one quarter, country identity carries 35% in the Pacific Alliance, the long-term share 20% in Uruguay and the Dominican Republic, and unemployment by education 35% in the Balkans.

**Cycles.** All four planes are stable spirals with eigenvalues $-0.042\pm0.089i$ for the long-term share, $-0.022\pm0.045i$ for vacancies, $-0.023\pm0.068i$ for the wage share and $-0.054\pm0.075i$ for informality. They rotate counterclockwise in 24 of 26, 14 of 19, 21 of 21 and 6 of 6 economies. The symmetric part is positive definite for the wage-share plane, positive semidefinite in 77% of bootstrap draws for informality, and indefinite for the long-term-share and vacancy planes, which therefore are not read as port-Hamiltonian with the identity energy. The Goodwin and Beveridge implied changes correlate with the four-quarter error at $+0.16$ $[+0.01,+0.28]$ and $+0.17$ $[+0.01,+0.33]$; adding them linearly barely changes the error. Unemployment leads informality by about four quarters.

**Uncertainty and the pandemic.** The group-conditional conformal intervals cover 93.7% of development outcomes, with group coverage between 0.88 and 0.94 and mean width 3.02 percentage points; the seed range covers 10.5% and Monte Carlo dropout 19.9%. In the only clean fold after the pandemic, 2022, downweighting the flagged targets lowers the four-quarter error by $-0.046$ $[-0.075,-0.021]$ against keeping them at full weight, while excluding every 2020 to 2021 target raises it by $+0.189$.

**Boundaries.** No learned model transfers to an unseen group: with the Balkans held out, an earlier version of the network without the seasonal term reached a four-quarter error of 2.064 against 1.690 for persistence; the group-out runs must be repeated with the final model. Learned country graphs inside the network, by attention or by a port-Hamiltonian coupling, add no accuracy and are not identifiable across seeds. The seasonal-profile stability behind H12 was measured on the zero-start network and must be re-measured on the final model. The pandemic rule rests on one clean fold. The cycle readings are descriptive and claim no causal mechanism.
