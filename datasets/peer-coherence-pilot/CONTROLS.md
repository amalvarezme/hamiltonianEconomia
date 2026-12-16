# Statistical unemployment forecast controls

Call `controls.predict(history, h, starts=starts)` for one country at one
origin, with `h` equal to 1 or 4 quarters. Pass a chronological list of arrays
of participation, employment and unemployment rates in percent (`P`, `E`, `U`)
ending at the origin, and one start index `4*year + quarter - 1` per array.
The last array must contain at least eight rows. Split histories at gaps and
known comparability breaks, even when break quarters are adjacent. The return
value maps `B0` through `B4` to unemployment rates in percent for the same
target quarter. None of these controls use post-origin observations or random
initialization.

| ID | Forecast at origin `t` for target `t+h` |
| --- | --- |
| B0 | Persistence: `U[t]`. |
| B1 | Seasonal naive: `U[t+h-4]`. |
| B2 | Dynamic regression with SARIMA errors (below). |
| B3 | `U[t]` plus half the mean of historical `U[s+h] - U[s]`, with `s` in the same calendar quarter as `t` and both endpoints in one segment. |
| B4 | Fixed-horizon forecast from a fitted employment/unemployment/inactivity Markov matrix (below). |

## B2: Dynamic regression with SARIMA errors

Regress unemployment on an intercept and lag-four participation and employment.
This lag is fixed and all required regressors, including at the four-quarter
horizon, are known at the origin. Center regressors and scale by their in-sample
standard deviations, with a 0.5 percentage-point floor. Model residuals with
SARIMA `(1,0,0) x (1,0,0)[4]`: at time `s`, the innovations are
`r[s] - phi*r[s-1] - Phi*r[s-4] + phi*Phi*r[s-5]`. The fit profiles conditional
least squares over each combination of `phi` and `Phi` on the nine-point grid
from -0.9 through +0.9. Penalize the squared standardized slopes by 0.1 and the
squared poles by `0.25 * max(var(U), 1)` in the summed squared-error objective.
Set presample residuals in each segment to zero; each segment needs four
quarters of burn-in for the regressors. This estimates the same regularized
model on short histories; a pole without evidence shrinks to zero instead of
substituting a different control. Recursively forecast residuals with zero
future innovations. Clip B2 and B3 forecasts to the [0, 100] rate range.
This is a parsimonious conditional fit, not maximum likelihood, order search,
or a claim of identifiability on sparse country histories.

## B4: Labour-state Markov proxy

Let `p = P/100`, `u = U/100`, and form population stocks `[p*(1-u), p*u, 1-p]`.
Use stock-implied employment instead of the separately reported employment rate
so that the three stocks add to one. Aggregate stocks do **not** identify
individual transitions. The forecast convention is minimum turnover: between
adjacent observations, retain the smaller of each state's two stocks, then
allocate each origin state's surplus to destination deficits in proportion to
their size. Pool these proxy flows over eligible within-segment pairs, add a
fixed 0.01 population-share retention pseudocount to each diagonal, and
normalize rows. The prior keeps unobserved states absorbing and avoids zero
forecast labour force when empirical transitions imply complete outflow.
Propagate the origin stock vector with the matrix raised to `h` and report
`100 * forecast_unemployed / (forecast_employed + forecast_unemployed)`.
Do not interpret the fitted matrix as measured worker mobility or any of these
controls as reproductions of published methods.
