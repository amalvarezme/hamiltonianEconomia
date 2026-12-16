# Latent midpoint response and exact interval

The forecast layer holds the latent state `z`, drive `u`, diagonal dissipation
`D = diag(d1,d2)`, readout `r`, offset `a0`, and gain `g` fixed while varying the
normalized circulation `k`. In a unit step,

```text
a(k) = a0 + g k                    J(a) = [[0,-a],[a,0]]
m    = (z' + z)/2                 z' - z = (J(a) - D)m + u
Δ(k) = rᵀ(z'(k) - z'(0))
```

This intervention changes interconnection, not an additive score or the
forcing. `Δ(0) = 0` by construction. This is a conditional model sensitivity,
not a causal effect of rewiring an economy.

## Storage identity

For `H(z) = zᵀz/2`, subtracting the two quadratic energies yields the exact
polarization identity `H(z') - H(z) = mᵀ(z' - z)`. Since `mᵀJ(a)m = 0`,

```text
H(z') - H(z) = -mᵀDm + mᵀu ≤ mᵀu  when d1,d2 ≥ 0.
```

Thus the skew term supplies no latent energy for any `k`. Unforced storage is
nonincreasing, and it is conserved if `D = 0` as well. This is a single-step
latent balance, not a conservation law for observed economic quantities or a
claim of global stability of the trained predictor. Passivity-consistent
port-Hamiltonian discretizations are established prior art: see
[Celledoni and Høiseth (2017)](https://arxiv.org/abs/1706.08621). The testable
architectural distinction here is where the measured circulation enters and
how its uncertainty propagates to a conditional score, not the integrator.

## Closed-form response and extrema

Let `α = 1 + d1/2`, `β = 1 + d2/2`, `s = √(αβ)`, `b = z + u/2`, and
`x = a(k)/(2s)`. Then `[[α,a/2],[-a/2,β]]m = b` with determinant
`αβ + a²/4 > 0`. Substituting the two-by-two inverse into `rᵀ(2m - z)` gives

```text
A = 2(r1 b1/α + r2 b2/β)        B = 2(r2 b1 - r1 b2)/s
f(x) = (A + B x)/(1 + x²)       Δ(k) = f(x) - f(x0),  x0 = a0/(2s).
```

The implementation factors the subtraction by `x - x0 = g k/(2s)` so a
small shift is not rounded away against a nonzero offset. The denominator
never vanishes. When `g ≠ 0`, interior extrema can occur only where
`B - 2 A x - B x² = 0`, the numerator of `f'(x)`. When `B ≠ 0`, the two
roots are distinct and the solver uses their product `-1` to avoid
cancellation. For `B = 0, A ≠ 0` the only root is zero; when `A = B = 0`
or `g = 0` the response is constant. The implementation evaluates both actual
endpoints, all in-range critical points, and `k = 0` if it is in range. This
is an exact range in real arithmetic, evaluated numerically in float64 (not
outward-rounded interval arithmetic). In particular, including a baseline
outside `[lo, hi]` would spuriously widen the range.

Example: with `z=(1,0)`, `r=(0,1)`, `D=u=0`, `a0=0`, and `g=2`, the
response is `2k/(1+k²)`. On `[-3,3]`, the endpoints give `[-0.6,0.6]` but
the exact range is `[-1,1]`, attained at `k=±1`. These extrema also capture
threshold tangencies: a score can touch a threshold without crossing it.

At a unique interior optimizer the location derivative multiplies
`∂Δ/∂k = 0`; detaching this location leaves the correct first derivative
of the optimized value. Endpoint locations retain gradients. Ties return
the first active candidate's derivative, not a claim that the envelope
is differentiable at branch switches. Tests compare the response and storage
balance to an independent direct solve, compare the extrema to a dense grid,
and check gradients on interior, endpoint, and degenerate branches.
