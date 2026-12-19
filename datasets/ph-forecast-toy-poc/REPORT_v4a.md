# v4a — when a signed Shapley explanation is not unique

**Finding.** Holding the Hamiltonian fixed does not, in general, identify the
interaction and dissipation contributions of state-dependent port-Hamiltonian
dynamics. Two strictly dissipative systems below have the same energy, ports,
state trajectories and outputs for every input path, yet assign opposite
signs to the interaction contribution. This is an analytical counterexample,
not a finding on unemployment or on fitted networks.

All [frozen checks](PREREG_v4a.md) passed without amendments. The pre-run
SHA-256 of that file was
04f8e8f6fee4da4def593ebadb154532bfa847b89b3027569f36d1e851360a86.
The earlier linear reversal was already known. The new check fixes the
energy and changes the admissible class of matrices.

## What can be identified?

**Constant matrices, fixed metric.** Let the unforced field in known
coordinates be $Ax=(J-R)Mx$ for all $x$, with known positive definite
$M$, constant skew $J$ and symmetric $R$. Then $B=AM^{-1}$ is fixed.
Its skew part is uniquely $J=(B-B^\top)/2$ and its negative symmetric
part is uniquely $R=-(B+B^\top)/2$. Strict dissipation also requires
$R\succ0$. Knowledge of the scalar forecast alone does not give $A$ or $M$.
Changing $M$ as in r07 reproduces the first driver's interaction terms
$-1/18$ and $+1/18$ at one step, with an identical total of $14/9$.

**State-dependent matrices, fixed metric.** Take $H(x)=x^\top x/2$ in two
dimensions, $Kx=(-x_2,x_1)^\top$, $a=\pm 1/2$ and $b=a/(1+x^\top x)$.
Set

$$
J_a(x)=b(x^\top x)K,\qquad
R_a(x)=I+b\left[(Kx)x^\top+x(Kx)^\top\right].
$$

In the orthonormal basis aligned with $x$ and $Kx$ for nonzero $x$, the
resistance eigenvalues are $1\pm b\|x\|^2$, both greater than $1/2$.
At zero the resistance is the identity. Since $(Kx)^\top x=0$,

$$
(J_a-R_a)x=-x,\qquad x^\top R_a x=\|x\|^2 .
$$

Changing the sign of $a$ reverses $J_a x$ but the resistance term exactly
compensates. Even the latent dissipation rate is unchanged. With identical
ports the forced vector field agrees everywhere. For this quadratic energy,
the discrete gradient is the midpoint itself, so the cancellation also holds
at every implicit midpoint substep. The port gain depends only on the first
midpoint coordinate in its second row, making the solve triangular and unique.

The fixed nonlinear decoder and its discrete gradient see the same endpoints.
The interaction increments thus change sign for every coalition. Shapley
linearity reverses every **nonzero** interaction attribution, leaving the sum
of the internal channels fixed. This proof uses a common readout, gradient
convention, state coordinates, time grid and port map. Equal predictive
accuracy alone does not imply even grouped invariance.

## Numerical audit

[test_v4a.py](test_v4a.py) enumerates 16 coalitions for each of 30 games
(480 trajectories). It uses the existing subset Shapley implementation and
independently averages over all 24 insertion orders. At fixed linear
parameters, scalar single-driver recurrences verify each signed contribution.
The nonlinear game has three active columns and a null; four cyclic shifts
check relabeling, not four independent replications.

First nonlinear driver, original labels, in synthetic output units:

| Months | Steps/month | Output SHAP, both | Interaction (+) | Interaction (−) | Signed resistance (+) | Signed resistance (−) | Forcing, both |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0.788532 | 0.060358 | −0.060358 | −0.454624 | −0.333908 | 1.182798 |
| 6 | 2 | 1.440871 | 2.162984 | −2.162984 | −12.358248 | −8.032281 | 11.636135 |
| 12 | 4 | 1.446580 | 4.942926 | −4.942926 | −28.597615 | −18.711764 | 25.101269 |

Counts below are **sign conflicts / width-only flags** at the frozen
thresholds. Each comparison pairs the same driver, horizon and labeling.

| Family | Pairs | Output | Interaction | Signed resistance | Forcing |
|---|---:|---:|---:|---:|---:|
| Linear, metric varied | 12 | 0 / 0 | 3 / 9 | 0 / 12 | 0 / 0 |
| Nonlinear, metric fixed | 48 | 0 / 0 | 36 / 0 | 12 / 24 | 0 / 0 |

All 36 active nonlinear comparisons (9 before relabeling) reversed interaction
sign. The 12 null comparisons stayed zero. The reporting rule withholds both
individual internal channels for all active pairs; it does **not** establish
useful selective coverage. Do not score these ambiguous signs as errors
against an arbitrarily designated true factorization.

| Maximum absolute error, unperturbed | Value |
|---|---:|
| State residual | 6.66e−16 |
| Energy balance | 5.33e−15 |
| Projected state residual | 1.90e−15 |
| Decoder chain rule | 8.88e−16 |
| Coalition output accounting | 1.42e−14 |
| Subset versus order average | 1.42e−14 |
| Efficiency | 7.11e−15 |
| Per-driver decomposition | 1.13e−14 |

The perturbed endpoint left an output gap of 0.01568682 without the projected
state residual. Replacing the decoder discrete gradient with its ordinary
midpoint gradient left a gap of 0.00740741 without the decoder defect.
Including the respective residual restored closure within 1e−10 in each case.

## Implication for v4b

Keep forecast SHAP as the primary scenario attribution. For synthetic recovery,
include an anchored linear control and explicitly restrict the admissible
decomposition before scoring separate signs. For ambiguous cases evaluate
detection, not sign correctness. Report coverage on active cases separately
from nulls. Agreement across trained seeds is not a proof of identification.
The analytical construction need not be exactly representable by the finite
network. No claims about its prevalence, learned recovery, causal effects or
forecasting accuracy follow from this audit.

Reproduce from this directory with the existing CPU environment:

    .venv/bin/python -B test_v4a.py
    .venv/bin/python -B -m unittest discover -s . -p 'test_*.py'
