# Pilot 3 · locked design before fitting

Question: when predicting a one-step E/U/I matrix, does an anchored port-Hamiltonian
(pH) layer outperform an otherwise identical Markov Transformer? Does its circulation
help? The measured targets are retrospective linked-survey estimates, **not** the
headline unemployment rates in pilots 1–2. No causal claim or national welfare interpretation.

## Design

- Use the unaltered [international snapshot](../international-labour-flows/README.md).
  Separate monthly and quarterly fits. One native year of continuous histories, no crossing
  missing or flagged tables. Training targets through 2019, validation 2020–22, test
  2023–25, 2026 unused. Prior descriptive work has seen the test period; exploratory only.
  No availability claim at real-time release dates. No missing flows or quarterly series
  inferred from monthly observations. No country ID, stock-difference proxy or future port.
- **Primary:** equal-economy mean absolute error in percentage points over all nine
  conditional probabilities, Eurostat countries with all 12 eligible 2023–25 targets.
  Primary contrast: full anchored pH minus full discrete Markov. Also compare to full
  continuous Markov (CTMC) and seasonal persistence. Negative favours the first method.
  Do not claim incremental value if it cannot beat the unanchored CTMC or if the gain
  exists only over a weak comparator. No claim that an anchored CTMC could not replicate pH.
- **Secondary:** all eligible quarterly economies; monthly panel and individual
  countries separately. Country-weighted MAE for unemployment in the linked sample:
  apply the forecast to the last available destination shares, compute 100 U/(E+U) and
  compare to the next linked-sample rate. Report a no-change rate control. The matched
  cohort can change between successive surveys. This checks a derived projection, not a
  directly trained target. Do not compare these errors numerically with the other pilots.
- Seasonal input anchor: log probabilities at the same phase last year, smoothed by adding
  0.0001 to each cell and renormalizing each row. All nine learned logits adjust that
  anchor. Feed all past log cells and cyclic sine/cosine of calendar phase to one
  Transformer layer (width 16, two heads, GELU, feed-forward width 32, no dropout).
  All tokens are historical. Input to the pH reference is the same lag window, never
  the target. No output correction after the dynamics. No circulation penalty tuned on test.
- Matched optimization: CPU float64, one thread, seed-paired initializations 801–805,
  40 full-batch AdamW updates per fit, learning rate 0.005, weight decay 0.01, clip
  global gradient norm at 1. Objective and earliest-minimum validation selection both
  use matrix MAE, average within country then across countries, no tuning by country.
- Discrete Markov, CTMC and anchored pH each train separately at circulation strength
  0, 0.5, 1. For each full checkpoint also switch off or halve the skew component
  **without** refitting. These interventions hold the other terms fixed. The fraction
  acts on stationary currents for the discrete layer and generator currents for continuous
  layers. It need not halve observed asymmetry after the matrix exponential. Include
  simple lag-one, seasonal and annual-window mean matrices without learning.
- Average seed **losses** before contrasts. For the balanced quarterly panel compute
  paired 95% percentile intervals by 5,000 circular resamples of length-four blocks,
  keeping all countries together at a date. For each monthly series use length 12 only
  on a contiguous stretch of at least 24 dates. Do not bridge missing months.
  With few annual blocks, report descriptive uncertainty only, not hypothesis-test
  decisions. Compare frozen and refitted interventions, and report countries harmed.
