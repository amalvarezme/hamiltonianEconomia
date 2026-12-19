"""Timing probe for experiment E1 of protocol v01: one representative monthly and quarterly fit per arm.

Builds the shared shell of the protocol (two latent coordinates, tanh encoder 24/16 with a residual
first coordinate, scalar decoder with hidden width 12 and bounded residual, two driver paths), the
three core arms (r08 pH, unconstrained vector field A, additive-input B with spectral bound 1 and
damping 1.5), matches control widths by total trainable parameters, and times the fixed training
budget (Adam, 300 steps, batch 64, lr 0.01 then 0.003 from step 225) in float64 on one thread with
the adaptive 2/4/8/16 substep policy. It is a cost measurement, not an evaluation: no score is
computed, compared or kept. Run with the toy venv:
    ../../ph-forecast-toy-poc/.venv/bin/python -B probe_e1.py
"""
import json
import math
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent.parent/'ph-forecast-toy-poc')]

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import enroll  # noqa: E402
import rebuild as base  # noqa: E402
import models  # noqa: E402

# models.py reads its latent dimension from a module global at call time; the E1 shell has two.
models.D = 2
LATENT, DRIVERS, HISTORY = 2, 2, 6
LADDER = models.ADAPTIVE_LADDER
STEPS, BATCH, LR, LR_LATE, LATE = 300, 64, .01, .003, 225
WIDTHS = range(4, 129)
BOUND = .3  # decoder residual bound, as in the v4b.6 student the protocol builds on
PROBES = {'monthly': dict(track='COL-M', iso='COL', leads=(6, 9, 12)),
          'quarterly': dict(track='four-Q', iso='COL', leads=(2, 3, 4))}
BALANCE_LIMIT = 1e-8


class AField(models.ImplicitCore):
    """Control A: unconstrained neural vector field, same implicit midpoint solver."""

    def __init__(self, width):
        super().__init__()
        self.net = models.mlp([LATENT + DRIVERS, width, width, LATENT])
        with torch.no_grad():
            self.net[-1].weight.mul_(.1)

    def rate(self, x, xp, w, collect=False):
        return self.net(torch.cat(((x + xp)/2, w), -1)), {}


class StableField(models.ImplicitCore):
    """E1 control B: -1.5 x + f(x) + G w. Only the pH arm has state-dependent ports."""

    weights = None

    def __init__(self, width):
        super().__init__()
        self.f_layers = nn.ModuleList([models.SNLinear(LATENT, width),
                                       models.SNLinear(width, LATENT)])
        self.G = nn.Parameter(.1 * torch.randn(LATENT, DRIVERS))
        self.register_buffer('kappa', torch.tensor(1.5))

    def f(self, x):
        first, second = self.f_layers
        if self.weights is None or torch.is_grad_enabled():
            return second(torch.tanh(first(x)))
        h = nn.functional.linear(x, self.weights[0], first.bias)
        return nn.functional.linear(h.tanh(), self.weights[1], second.bias)

    def rate(self, x, xp, w, collect=False):
        midpoint = (x + xp) / 2
        return -self.kappa * midpoint + self.f(midpoint) + w @ self.G.T, {}


def core(arm, width):
    if arm == 'ph':
        return models.PHCore(width, n_drivers=DRIVERS)
    if arm == 'a':
        return AField(width)
    return StableField(width)


class Shell(nn.Module):
    def __init__(self, arm, width, cached=True):
        super().__init__()
        self.core = core(arm, width)
        self.encoder = models.mlp([3*HISTORY, 24, 16, LATENT])
        self.decoder = models.mlp([LATENT, 12, 1])
        self.log_sigma = nn.Parameter(torch.tensor(math.log(.2)))
        self.cached = cached and arm == 'b'
        self.reset_stats()

    def reset_stats(self):
        self.stats = dict(substeps={str(s): 0 for s in LADDER}, retries=0,
                          residual=0., fallback=0, iterations=0, max_ratio=None,
                          balance=0. if isinstance(self.core, models.PHCore) else None)

    def initial(self, history):
        last = history[:, HISTORY-1]
        return torch.stack((last, torch.zeros_like(last)), 1) + self.encoder(history)

    def decode(self, x):
        return x[:, 0] + BOUND*self.decoder(x).squeeze(-1).tanh()

    def month(self, x, w):
        stats = self.stats
        for s in LADDER:
            self.core.reset_month()
            y = x
            for _ in range(s):
                y, aux = self.core.substep(y, w, 1/s, collect=True)
                residual = float(aux['res_norm'].max())
                ratio = aux['contraction_ratio']
                # A first-iteration convergence has no previous error for a ratio.
                if not math.isfinite(residual) or not torch.isfinite(y).all():
                    raise ArithmeticError('nonfinite implicit solve')
                if aux['iters'] > 1 and not math.isfinite(ratio):
                    raise ArithmeticError('nonfinite contraction ratio')
                if float(aux['converged_frac']) != 1 or residual > self.core.tol or ratio > .5:
                    reason = f"ratio={ratio}, residual={residual}, converged={float(aux['converged_frac'])}"
                    break
                if stats['balance'] is not None:
                    balance = float(aux['balance_err'].abs().max())
                    if not math.isfinite(balance) or balance > BALANCE_LIMIT:
                        raise ArithmeticError(f'pH balance error: {balance}')
                    stats['balance'] = max(stats['balance'], balance)
                    stats['fallback'] += int(aux['fallback'].sum())
                stats['residual'] = max(stats['residual'], residual)
                stats['iterations'] = max(stats['iterations'], aux['iters'])
                if math.isfinite(ratio):
                    stats['max_ratio'] = max(stats['max_ratio'] or 0., ratio)
            else:
                stats['substeps'][str(s)] += 1
                return y
            if s != LADDER[-1]:
                stats['retries'] += 1
        raise ArithmeticError(f'unresolved solve at {s} substeps: {reason}')

    def forecast(self, history, w, steps):
        x, ys = self.initial(history), []
        if self.cached:
            # Sharing autograd nodes changes gradient summation order and the
            # training trajectory. Keep differentiable calls identical to B.
            with torch.no_grad():
                self.core.weights = tuple(layer.weight_sn() for layer in self.core.f_layers)
        try:
            for t in range(steps):
                x = self.month(x, w[:, t])
                ys.append(self.decode(x))
            out = torch.stack(ys, 1)
            if not torch.isfinite(out).all():
                raise ArithmeticError('nonfinite forecast')
            return out
        finally:
            if self.cached:
                self.core.weights = None


def params(net):
    return sum(p.numel() for p in net.parameters() if p.requires_grad)


def matched_widths():
    torch.manual_seed(0)
    target = params(Shell('ph', 16))
    widths, counts = {'ph': 16}, {'ph': target}
    for arm in ('a', 'b'):
        best = min(WIDTHS, key=lambda w: (abs(params(Shell(arm, w)) - target), w))
        counts[arm] = params(Shell(arm, best))
        if abs(counts[arm] - target) > .05*target:
            raise SystemExit(f'Parameter matching failed for {arm}: {counts[arm]} vs {target}')
        widths[arm] = best
    return widths, counts


def verified_keys():
    manifest = json.loads((enroll.OUT/'manifest.json').read_text())
    if manifest['blocked_tracks'] or manifest['variant'] != enroll.VARIANT:
        raise ValueError('enrollment blocked or wrong variant')
    for name in ('panel.csv', 'expanded/additional_series.csv', 'temporal/windows.csv', 'temporal/manifest.json'):
        digest = base.digest(base.OUT/name)
        if digest != manifest['inputs'][name] or digest != enroll.LOCKED.get(name, digest):
            raise ValueError(f'enrollment input changed: {name}')
    checks, keys, ledger = enroll.run()
    if ledger or len(keys) != 618 or not checks:
        raise ValueError('enrollment checks failed')
    for name, rows in [('keys.csv', keys), ('checks.csv', checks), ('exclusions.csv', ledger)]:
        path = enroll.OUT/name
        if base.digest(path) != manifest['outputs'][name]['sha256']:
            raise ValueError(f'enrollment artifact changed: {name}')
        if list(enroll.audit_time.read_frozen(path)) != [{k: str(v) for k, v in row.items()} for row in rows]:
            raise ValueError(f'enrollment mismatch: {name}')
    return keys


def standardize(data):
    if not np.isfinite(data).all():
        raise ValueError('nonfinite input')
    constant = np.ptp(data, axis=0) == 0
    z = (data - data.mean(0))/np.where(constant, 1., data.std(0))
    z[:, constant] = 0.
    return z, constant.tolist()


def windows(track, iso):
    """Last origin of the track: training-only standardization, resolved anchors, carried-forward drivers."""
    keys = [k for k in verified_keys() if k['scenario'] == track and k['iso'] == iso]
    origin = max(k['origin'] for k in keys)
    key = next(k for k in keys if k['origin'] == origin)
    if key['cutoff'] != origin:
        raise ValueError('price_check has no delay')
    rows = enroll.load_panel()
    lo, hi = base.index(min(k['start'] for k in keys)), base.index(key['cutoff'])
    data = np.array([[float(rows[key['series'], t][c]) for c in ('unemployment_pct', key['price_column'],
                      'gem_fx_lcu_usd')] for t in range(lo, hi+1)])
    z, constant = standardize(data)
    return dict(origin=origin, series=key['series'], start=base.period(lo, track[-1]), cutoff=key['cutoff'],
                periods=len(z), constant=constant, z=torch.from_numpy(z))


def examples(z, leads):
    """Anchors with six past steps; target at each lead only if it resolves by the cutoff."""
    n, top = len(z), max(leads)
    anchors = [a for a in range(HISTORY-1, n) if a + min(leads) <= n-1]
    history = torch.stack([z[a-HISTORY+1:a+1].T.reshape(-1) for a in anchors])
    drivers = torch.stack([z[a, 1:].expand(top, DRIVERS) for a in anchors])
    target = torch.full((len(anchors), len(leads)), float('nan'), dtype=z.dtype)
    for i, a in enumerate(anchors):
        for j, lead in enumerate(leads):
            if a + lead <= n-1:
                target[i, j] = z[a+lead, 0]
    return history, drivers, target


def fit(arm, width, data, leads, seed=0, *, steps=STEPS, cached=True):
    torch.manual_seed(seed)
    net = Shell(arm, width, cached=cached)
    history, drivers, target = examples(data['z'], leads)
    optimizer = torch.optim.Adam(net.parameters(), lr=LR)
    sigma_steps = [lead-1 for lead in leads]

    start = time.perf_counter()
    for step in range(steps):
        if step == LATE:
            optimizer.param_groups[0]['lr'] = LR_LATE
        idx = torch.randint(len(history), (BATCH,))
        optimizer.zero_grad()
        try:
            y = net.forecast(history[idx], drivers[idx], max(leads))[:, sigma_steps]
        except ArithmeticError as exc:
            raise ArithmeticError(f'training step {step+1}: {exc}') from exc
        resolved = ~torch.isnan(target[idx])
        # Zero-fill unresolved targets before the loss: a masked NaN still poisons the gradient (0*NaN).
        r = (torch.where(resolved, target[idx], 0.) - y)/net.log_sigma.exp()
        nll = .5*r.square() + net.log_sigma
        per_lead = [nll[resolved[:, j], j].mean() for j in range(len(leads)) if resolved[:, j].any()]
        loss = torch.stack(per_lead).mean()
        if not torch.isfinite(loss):
            raise ArithmeticError(f'nonfinite training loss at step {step+1}')
        loss.backward()
        optimizer.step()
    train = time.perf_counter() - start
    training = net.stats
    count = params(net)
    if not all(torch.isfinite(p).all() for p in net.parameters()):
        raise ArithmeticError('nonfinite fitted parameters')
    net.eval().requires_grad_(False)
    z = data['z']
    test_history = z[-HISTORY:].T.reshape(1, -1)
    test_drivers = z[-1, 1:].expand(1, max(leads), DRIVERS)
    net.reset_stats()
    start = time.perf_counter()
    try:
        net.forecast(test_history, test_drivers, max(leads))
    except ArithmeticError as exc:
        raise ArithmeticError(f'prediction: {exc}') from exc
    predict = time.perf_counter() - start
    return dict(arm=arm, width=width, parameters=count, anchors=len(history),
                train_seconds=train, forecast_seconds=predict, seconds_per_step=train/steps,
                training=training, prediction=net.stats)


def projection(results):
    """Wall-clock forecast of the registered E1 budget from the measured single-thread fit times."""
    per = {kind: {r['arm']: r['train_seconds'] + r['forecast_seconds'] for r in rows} for kind, rows in results.items()}
    seeds = 6
    calendars = {  # country-origins per track and frequency (protocol E1 cost paragraph, enrollment keys)
        'primary': dict(monthly=84, quarterly=17*4 + 9*6),
        'lag1': dict(monthly=84, quarterly=16*4 + 8*6),
        'lag2': dict(monthly=83, quarterly=15*4),
    }
    out = {}
    for name, counts in calendars.items():
        cpu = sum(counts[kind]*seeds*sum(per[kind].values()) for kind in counts)
        out[name] = dict(country_origins=sum(counts.values()), neural_fits=sum(counts.values())*3*seeds,
                         cpu_hours=round(cpu/3600, 2),
                         wall_hours_20_processes=round(cpu/3600/20, 2))
    return out


if __name__ == '__main__':
    from local_probe import main
    main()
