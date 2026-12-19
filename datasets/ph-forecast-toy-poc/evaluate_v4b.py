"""v4b: local paired neural identification audit. See PREREG_v4b.md."""
import copy
import hashlib
import json
import sys
from pathlib import Path
import time

import numpy as np
import torch

from evaluate import exact_shapley
from models import PHCore, mlp


A = torch.tensor([[-1., 1., 0.], [0., -1., 0.], [0., 0., -1.]])
PORTS = .4 * torch.tensor([[1., 1., 0.], [0., 1., 0.], [1., -1., 1.], [0., 0., 0.]])
READOUT = torch.tensor([1., 1., .5])
HORIZONS = (1, 6, 12)
ARMS = ('fixed', 'known_H', 'learned_H')
Y, J, NEG_R, G, RES = range(5)
DT = .5
N = 32
HERE = Path(__file__).resolve().parent


class Fixed(PHCore):
    def mats(self, xb):
        def batch(matrix):
            return matrix.expand(len(xb), -1, -1)
        return batch((A - A.T)/2), batch(-(A + A.T)/2), batch(PORTS.T)


def cores():
    fixed, known = Fixed(), PHCore()
    for core in (fixed, known):
        with torch.no_grad():
            core.B.copy_(torch.eye(3) * (1 - core.m0)**.5)
            core.psi_w2.zero_()
            core.l2.bias[:9].zero_()
            core.l2.bias[9:18].copy_((.8 * torch.eye(3)).flatten())
    learned = copy.deepcopy(known)
    fixed.requires_grad_(False)
    for name, param in known.named_parameters():
        if name == 'B' or name.startswith('psi_'):
            param.requires_grad_(False)
    return fixed, known, learned


def training_data():
    gen = torch.Generator().manual_seed(40701)
    x = 4 * torch.rand(4096, 3, generator=gen) - 2
    w = 2 * torch.rand(4096, 4, generator=gen) - 1
    return x, w, x @ A.T + w @ PORTS, x @ READOUT


def fit(seed, data):
    torch.manual_seed(seed)
    head = mlp([3, 24, 24, 1])
    models = cores()
    params = [p for net in (head, *models) for p in net.parameters() if p.requires_grad]
    optimizer = torch.optim.Adam(params, lr=.005)
    for step in range(600):
        if step == 450:
            optimizer.param_groups[0]['lr'] = .001
        ix = torch.randint(len(data[0]), (128,))
        x, w, rates, y = [a[ix] for a in data]
        optimizer.zero_grad()
        loss = (head(x).squeeze(-1) - y).square().mean()
        for core in models[1:]:
            # Continuous field targets: use gradH rather than a zero-length step.
            j, r, g = core.mats(x)
            dx = ((j-r) @ core.gradH(x).unsqueeze(-1) + g @ w.unsqueeze(-1)).squeeze(-1)
            loss = loss + (dx - rates).square().mean()
        loss.backward()
        optimizer.step()
    return head, models


def scenarios(seed, n=N):
    rng = np.random.default_rng(seed)
    x0 = rng.uniform(-.5, .5, (n, 3))
    w = rng.choice([-1., 1.], (n, 4)) * rng.uniform(.5, 1., (n, 4))
    # A player is one labeled path. Map its label to its physical port per game.
    order = (np.arange(4)[None, :] - np.arange(n)[:, None]) % 4
    masks = (np.arange(16)[:, None] >> np.arange(4)) & 1
    paths = np.einsum(
        'mk,nk,nkj->mnj', masks, w, np.eye(4)[order])
    active = np.broadcast_to((order != 3)[..., None], (n, 4, len(HORIZONS)))
    force = paths @ PORTS.numpy()
    # Analytical recurrence for each coalition, with an independent channel
    # formula. Bypass all learned modules and the implicit solver.
    x = np.broadcast_to(x0, force.shape).copy()
    channels = np.zeros((*force.shape[:2], 5))
    snapshots = []
    for step in range(1, 2*max(HORIZONS)+1):
        mid = (x + DT*force/2)/(1 + DT/2)
        mid[..., 0] += DT * mid[..., 1]/(2 + DT)
        u, v, z = np.moveaxis(mid, -1, 0)
        channels[..., 0] += DT*(v-u)/2
        channels[..., 1] += DT*(-u-v-z)/2
        channels[..., 2] += DT*(force @ READOUT.numpy())
        # Perturbation of J by ±0.25; the signed resistance term compensates.
        norm2 = u*u + v*v
        channels[..., 3] += DT*.25*norm2*(u-v)/(1 + norm2)
        channels[..., 4] += DT*norm2*(u-v)/(.001 + norm2)
        x = 2*mid - x
        if step in [2*h for h in HORIZONS]:
            snapshots.append(np.concatenate([(x @ READOUT.numpy())[..., None], channels], axis=-1))
    games = np.stack(snapshots, axis=2)  # mask, scenario, horizon, channel
    # Linear components admit a direct singleton-minus-empty reference.
    reference = (games[[1, 2, 4, 8]] - games[0]).swapaxes(0, 1)[..., :5]
    perturb = exact_shapley(lambda mask: games[mask, ..., 4:], 4).swapaxes(0, 1)
    reference[..., RES] = 0.
    ambiguous = np.abs(perturb) > np.abs(reference[..., J, None]) + .01
    return dict(x0=x0, paths=paths, active=active, ambiguous=ambiguous[..., 0],
                stress=ambiguous[..., 1],
                target=games[..., Y], reference=reference)


@torch.no_grad()
def rollout(core, decode, data):
    w = torch.from_numpy(data['paths'].reshape(-1, 4))
    x = torch.from_numpy(data['x0']).repeat(16, 1)
    y0 = y = decode(x)
    sums = torch.zeros(len(x), 4)
    snapshots, errors = [], {}

    def check(name, diff):
        peak = float(diff.abs().max())
        if not np.isfinite(peak) or peak >= 1e-8:
            raise ArithmeticError(f'{name} failed: {peak}')
        errors[name] = max(errors.get(name, 0.), peak)

    for step in range(1, 2*max(HORIZONS)+1):
        xp, aux = core.substep(x, w, DT, collect=True)
        if float(aux['converged_frac']) < 1:
            raise ArithmeticError('implicit solve did not converge')
        check('state', aux['res_norm'])
        check('energy', aux['balance_err'])
        mid, dx, yp = (x + xp)/2, xp - x, decode(xp)
        with torch.enable_grad():
            q, = torch.autograd.grad(decode(mid.requires_grad_()).sum(), mid)
        dy = yp - y
        norm2 = dx.square().sum(1)
        correction = (dy - (q*dx).sum(1)) / norm2.clamp_min(1e-24)
        q += torch.where(norm2 > 1e-24, correction, 0.)[:, None] * dx
        j, r, g = core.mats(mid)
        grad = aux['gbar'].unsqueeze(-1)
        fields = torch.cat((j @ grad, -r @ grad, g @ w.unsqueeze(-1)), dim=2)
        sums[:, :3] += DT * (q.unsqueeze(-1)*fields).sum(1)
        state = (q*(dx - DT*fields.sum(2))).sum(1)
        defect = dy - (q*dx).sum(1)
        check('decoder', defect)
        sums[:, 3] += state + defect
        x, y = xp, yp
        if step in [2*h for h in HORIZONS]:
            check('accounting', y - y0 - sums.sum(1))
            snapshots.append(torch.cat((y[:, None], sums), dim=1).view(16, -1, 5))
    games = torch.stack(snapshots, dim=2).numpy()
    phi = exact_shapley(games.__getitem__, 4).swapaxes(0, 1)
    check('efficiency', torch.from_numpy(phi.sum(1) - (games[-1] - games[0])))
    check('driver', torch.from_numpy(phi[..., Y] - phi[..., 1:].sum(-1)))
    return games[..., Y], phi, errors


def screen(values, mask, truth=None):
    """Rows are admitted models. Do not score sign accuracy on ambiguous splits."""
    if truth is not None:
        mask = mask & (np.abs(truth) > .01)
    vals = values[:, mask]
    lo, hi = vals.min(0), vals.max(0)
    conflict = (lo < -.01) & (hi > .01)
    wide = (hi - lo > .05) & ~conflict
    keep = ~(conflict | wide)
    result = dict(cells=keep.size, conflicts=int(conflict.sum()), width_only=int(wide.sum()),
                  coverage=float(keep.mean()) if keep.size else None)
    if truth is not None:
        wrong = vals.mean(0)*np.sign(truth[mask]) <= .01
        result.update(error=float(wrong[keep].mean()) if keep.any() else None,
                      random_error=float(wrong.mean()) if wrong.size else None)
    return result


def rmse(y, scenarios):
    return float(np.sqrt(np.mean((y[-1] - scenarios['target'][-1])**2)))


def summarize(rows, attributions, data):
    valid = [r for r in rows if 'failure' not in r]
    result = dict(runs=rows)
    if not valid:
        return result
    limit = min(r['validation_rmse'] for r in valid)*1.5 + .01
    admitted = [r for r in valid if r['validation_rmse'] <= limit]
    ids = [r['seed'] for r in admitted]
    result.update(validation_limit=limit, admitted=ids,
                  median={k: float(np.median([r[k] for r in admitted]))
                          for k in ('test_rmse', 'mae_Y', 'mae_J', 'mae_negR', 'mae_G', 'null_Y')})
    if len(ids) < 2:
        return result
    values = np.stack([attributions[i] for i in ids])
    ref = data['reference']
    active = data['active']
    spread = {name: screen(values[..., i], active) for i, name in enumerate(('Y', 'J', 'negR', 'G'))}
    spread['internal'] = screen(values[..., J] + values[..., NEG_R], active)
    spread['output_sign'] = screen(values[..., Y], active, ref[..., Y])
    if admitted[0]['arm'] == 'fixed':
        spread['J_sign'] = screen(values[..., J], active, ref[..., J])
    else:
        for label in ('ambiguous', 'stress'):
            spread[label] = screen(values[..., J], data[label] & active)
    result['screen'] = spread
    return result


def run():
    torch.set_num_threads(1)
    started = time.monotonic()
    training = training_data()
    validation, test = scenarios(40702), scenarios(40703)
    rows = {arm: [] for arm in ARMS}
    saved = {arm: {} for arm in ARMS}
    for seed in range(8):
        head, models = fit(seed, training)
        for arm, core in zip(ARMS, models):
            count = sum(p.numel() for net in (core, head) for p in net.parameters() if p.requires_grad)
            row = dict(arm=arm, seed=seed, parameters=count)
            rows[arm].append(row)
            try:
                def decode(x):
                    return head(x).squeeze(-1)
                y_val, _, val_errors = rollout(core, decode, validation)
                row['validation_rmse'] = rmse(y_val, validation)
                y, phi, test_errors = rollout(core, decode, test)
                row['test_rmse'] = rmse(y, test)
                row['checks'] = {k: max(v, test_errors[k]) for k, v in val_errors.items()}
                active = test['active']
                mae = np.abs(phi - test['reference'])[active].mean(axis=0)
                for channel, value in zip(('Y', 'J', 'negR', 'G'), mae[:4]):
                    row['mae_'+channel] = float(value)
                row['null_Y'] = float(np.abs(phi[..., Y][~active]).mean())
                saved[arm][seed] = phi
            except ArithmeticError as exc:
                row['failure'] = str(exc)
        elapsed = time.monotonic() - started
        print(f'Completed seed {seed} in {elapsed:.2f}s cumulative', file=sys.stderr, flush=True)
        if seed < 7 and elapsed * 8 / (seed + 1) >= 900:
            raise RuntimeError('Local pilot exceeds the 15-minute budget')
    results = {k: summarize(rows[k], saved[k], test) for k in ARMS}
    results['metadata'] = dict(
        torch=torch.__version__, numpy=np.__version__, horizons=HORIZONS,
        sha256={name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                for name in ('PREREG_v4b.md', 'evaluate_v4b.py', 'models.py', 'evaluate.py')})
    return results


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False, indent=2))
