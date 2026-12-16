# Transition maps for the circulation pilot

The common Transformer proposes a positive row-stochastic matrix $P$ per
forecast origin, using a row-wise softmax. The state order is employment,
unemployment, inactivity (E/U/I), with origins on rows. The history-only
reference $P_h$ is a smoothed arithmetic mean of observed matrices available
at that origin. Only the anchored map uses $\pi_h=\operatorname{stationary}(P_h)$;
both model inputs and the construction of $P_h$ exclude the forecast target.

## Matched output heads

- **Discrete Markov (markov).** Let $D_P=\operatorname{diag}(\pi_P)$ for
  the stationary law of $P$. The time reverse is $P^*=D_P^{-1}P^\top D_P$.
  Form $P_{\rm rev}=(P+P^*)/2$ and return
  $(1-\alpha)P_{\rm rev}+\alpha P$. All strengths preserve $\pi_P$;
  $\alpha=0$ imposes detailed balance and $\alpha=1$ returns $P$.
- **Unanchored continuous-time Markov (ctmc).** Build a row generator with
  $Q_{ij}=-\log(P_{ii})P_{ij}/(1-P_{ii})$ for $j\ne i$, and
  $Q_{ii}=-\sum_{j\ne i}Q_{ij}$. This matches the no-jump probability to
  $P_{ii}$, not necessarily the probability of being back in the same state
  at the end of the interval. This construction is not a matrix logarithm;
  $\exp Q$ need not equal $P$. Let $\pi_Q$ be the stationary law of
  $Q$, $D_Q=\operatorname{diag}(\pi_Q)$, $L=D_QQ$,
  $S=(L+L^\top)/2$, and $A=(L-L^\top)/2$. The head returns
  $\exp[D_Q^{-1}(S+\alpha A)]$ for one observation interval.
- **History-anchored port-Hamiltonian (ph).** Keep $S$ and $A$ from
  the same construction and substitute $D_h=\operatorname{diag}(\pi_h)$
  for $D_Q$. The head returns $\exp[D_h^{-1}(S+\alpha A)]$.
  The context and all coefficients stay fixed within the interval; only
  subsequent forecast origins can change them.

Both continuous generators have zero row sums and nonnegative off-diagonals:
$S+\alpha A$ blends $L$ and $L^\top$ for $\alpha\in[0,1]$.
The exponential therefore conserves probability and has no need for clipping
or renormalization. Both heads retain their own stationary law at all strengths;
$\alpha=0$ gives detailed balance. Three-state spanning-tree weights compute
the stationary laws from off-diagonal transition probabilities or rates.

## Port-Hamiltonian interpretation and limits

For column state shares $z$, set
$H(z)=\tfrac12(z-\pi_h)^\top D_h^{-1}(z-\pi_h)$,
$J=-\alpha A$ and $R=-S$. Then
$\dot z=(J-R)\nabla H$ is exactly
$\dot z=[D_h^{-1}(S+\alpha A)]^\top z$, since $S\mathbf{1}=A\mathbf{1}=0$.
$J$ is skew-symmetric and $R$ is positive semidefinite: its quadratic form
is $\sum_{i<j}S_{ij}(v_i-v_j)^2$ on any vector $v$. Consequently $H$
does not increase within an interval. It is a quadratic discrepancy from a
history-anchored stationary law, **not** physical or economic energy; it may
change when the anchor changes between forecast origins.

The anchored layer is also exactly a history-anchored CTMC. An advantage over
the unanchored CTMC is evidence about this anchoring choice in this pilot, not
an advantage of Hamiltonian dynamics over Markov dynamics in general. The
discrete control alone cannot distinguish anchoring from continuous-time
parameterization. At fixed proposal and reference, $\alpha=.5$ halves the
antisymmetric **generator** flow for the continuous heads, not necessarily the
circulation in the observed one-interval transition matrix. Report frozen
full-model interventions separately from comparisons between refitted arms,
which can change the proposal itself.
