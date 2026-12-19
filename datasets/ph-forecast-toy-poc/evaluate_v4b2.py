"""Output-only v4b.2 pilot. Diagnostics to stderr; reproducible JSON to stdout."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch
from torch import nn

from evaluate import exact_shapley
from models import ImplicitCore, mlp


PORTS = np.array([[.4, .3], [0., .45], [.3, -.35], [0., 0.]])
HORIZONS = (1, 6, 12)
DT = .5
BOUND = .8
EPS = .01


def simulate(seed, n, reference=False):
    """Independent scalar midpoint equations; never return latent targets to fit()."""
    rng = np.random.default_rng(seed)
    state = rng.uniform(-.6, .6, (n, 2))
    past = rng.uniform(-1., 1., (n, 6, 4))
    scale = np.array([.2, .6, 1.2, 1.8])[np.arange(n) % 4]
    scenario = scale[:, None] * rng.uniform(-1., 1., (n, 4))
    outputs = []
    for month in range(18):
        force = (past[:, month] if month < 6 else scenario) @ PORTS
        for _ in range(2):
            mid = state
            for _ in range(60):
                u, v = mid.T
                rate = np.column_stack((-.35*v - (.58+.15*np.tanh(2*u+v))*u,
                                        .35*u - (.58-.15*np.tanh(u-2*v))*v))
                new = state + .25*(rate + force)
                if np.max(np.abs(new-mid)) < 1e-13:
                    break
                mid = new
            else:
                raise ArithmeticError('simulator did not converge')
            state = 2*new - state
        if month == 5:
            origin = state.copy()
        outputs.append(state[:, 0])
    outputs = np.stack(outputs, axis=1)
    history = np.column_stack((outputs[:, :6], past.reshape(n, -1)))
    data = tuple(torch.from_numpy(v) for v in (history, scenario, outputs[:, 6:]))
    if reference:
        order = np.stack([rng.permutation(4) for _ in range(n)])
        return data, (torch.from_numpy(origin), order)
    return data


def rotate(x):
    return torch.stack((-x[:, 1], x[:, 0]), dim=1)


class Dynamics(ImplicitCore):
    def rate(self, x, xp, w, collect=False):
        z = (x+xp)/2
        rotation, resistance, port = self.fields(z, w)
        rate = rotation - resistance + port
        return rate, {} if collect else None


class Teacher(Dynamics):
    def fields(self, z, w):
        u, v = z.T
        r = torch.stack((.58+.15*torch.tanh(2*u+v), .58-.15*torch.tanh(u-2*v)), 1)
        return .35*rotate(z), r*z, w @ torch.from_numpy(PORTS)


class Student(Dynamics):
    def __init__(self):
        super().__init__()
        self.encoder = mlp([30, 24, 16, 1])
        self.drag = mlp([2, 12, 2])
        self.omega = nn.Parameter(torch.zeros(()))
        self.ports = nn.Parameter(.1*torch.randn(4, 2))

    def initial(self, history):
        return torch.cat((history[:, 5:6], self.encoder(history)), dim=1)

    def fields(self, z, w):
        rotation = (.1+.5*self.omega.sigmoid()) * rotate(z)
        return rotation, (.4+.4*self.drag(z).sigmoid()) * z, w @ self.ports


def predict(model, inputs, w, months):
    x = model.initial(inputs) if isinstance(model, Student) else inputs
    ys = []
    model.reset_month()
    for _ in range(months):
        for _ in range(2):
            x, _ = model.substep(x, w, DT)
        ys.append(x[:, 0])
    if model.month_conv_min < 1:
        raise ArithmeticError('nonconvergent forecast')
    return torch.stack(ys, dim=1)


def fit(seed, data):
    torch.manual_seed(seed)
    model = Student()
    opt = torch.optim.Adam(model.parameters(), lr=.01)
    for step in range(300):
        if step == 225:
            opt.param_groups[0]['lr'] = .003
        ix = torch.randint(len(data[0]), (64,))
        history, w, y = (v[ix] for v in data)
        opt.zero_grad()
        loss = (predict(model, history, w, 6) - y[:, :6]).square().mean()
        loss.backward()
        opt.step()
    return model.eval()


def active_cells(order):
    return np.broadcast_to((order != 3)[..., None], (*order.shape, 3))


def increments(z, a):
    """Explicit admissible matrix increments for a fixed-energy two-state core."""
    p = rotate(z)
    d = .2 + z.square().sum(1)
    s = z.square().sum(1)
    skew = (a*s/d)[:, None, None] * z.new_tensor([[0., -1.], [1., 0.]])
    outer = p[:, :, None]*z[:, None, :]
    drag = (a*(outer+outer.mT) + 3*abs(a)*p[:, :, None]*p[:, None, :])/d[:, None, None]
    return skew, drag


@torch.no_grad()
def game(model, inputs, scenario, order, a=0.):
    """Return per-cell [output, J, slope wrt a, -R, G, residual] Shapley values."""
    n = len(inputs)
    # order[game, label] is the physical column. Reorder masks, not observations.
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    masks = torch.from_numpy(bits[:, np.argsort(order, axis=1)])
    w = (scenario[None] * masks).reshape(-1, 4)
    x0 = model.initial(inputs) if isinstance(model, Student) else inputs
    x = x0.repeat(16, 1)
    total = torch.zeros(len(x), 5)
    snapshots, errors = [], {}

    def check(name, diff):
        peak = float(diff.abs().max())
        if not np.isfinite(peak) or peak >= 1e-8:
            raise ArithmeticError(f'{name} {peak}')
        errors[name] = max(errors.get(name, 0.), peak)

    for step in range(1, 25):
        xp, aux = model.substep(x, w, DT, collect=True)
        if float(aux['converged_frac']) < 1:
            raise ArithmeticError('nonconvergent coalition')
        z = (x+xp)/2
        j, r, port = model.fields(z, w)
        slope = -z[:, 1]*z.square().sum(1)/(.2 + z.square().sum(1))
        if a:
            dj, dr = increments(z, a)
            j += (dj @ z[..., None]).squeeze(-1)
            r += (dr @ z[..., None]).squeeze(-1)
        residual = xp-x-DT*(j-r+port)
        check('state', residual)
        check('energy', (xp.square()-x.square()).sum(1)/2 - DT*(z*(port-r)).sum(1))
        total += torch.stack((DT*j[:, 0], DT*slope, -DT*r[:, 0],
                              DT*port[:, 0], residual[:, 0]), 1)
        x = xp
        if step in [2*h for h in HORIZONS]:
            snap = torch.cat((x[:, :1], total), 1).view(16, n, 6)
            check('accounting', snap[..., 0]-x0[:, 0]-snap[..., [1, 3, 4, 5]].sum(-1))
            snapshots.append(snap)
    values = torch.stack(snapshots, 2).numpy()
    phi = exact_shapley(values.__getitem__, 4).swapaxes(0, 1)
    check('efficiency', torch.from_numpy(phi.sum(1)-(values[-1]-values[0])))
    check('split', torch.from_numpy(phi[..., 0]-phi[..., [1, 3, 4, 5]].sum(-1)))
    return phi, errors


def margin(phi):
    return BOUND*np.abs(phi[..., 2])-np.abs(phi[..., 1])


def top(values, fraction):
    withheld = np.zeros(len(values), dtype=bool)
    withheld[np.argsort(-values, kind='stable')[:round(len(values)*fraction)]] = True
    return withheld


def score(truth, sign, pred, withheld):
    ambiguous, stable = truth > EPS, truth < -EPS
    kept = stable & ~withheld
    return dict(withheld=int(withheld.sum()), stable_kept=int(kept.sum()),
                sensitivity=float(withheld[ambiguous].mean()) if ambiguous.any() else None,
                false_positive=float(withheld[stable].mean()) if stable.any() else None,
                stable_error=float((pred[kept]*sign[kept] <= EPS).mean()) if kept.any() else None)


def screens(oracle, fits, order):
    active = active_cells(order)
    avg = fits.mean(0)
    truth = margin(oracle)[active]
    sign = np.sign(oracle[..., 1][active])
    pred = avg[..., 1][active]
    criteria = dict(structural=margin(fits).mean(0)[active],
                    spread=np.ptp(fits[..., 1], axis=0)[active],
                    magnitude=np.abs(avg[..., 0][active]))
    ambiguous, stable = int((truth > EPS).sum()), int((truth < -EPS).sum())
    result = dict(ambiguous=ambiguous, stable=stable, unresolved=len(truth)-ambiguous-stable,
                  evaluable=min(ambiguous, stable) >= 30,
                  output_mae=float(np.abs(avg[..., 0]-oracle[..., 0])[active].mean()),
                  null_mae=float(np.abs(avg[..., 0])[~active].mean()),
                  no_screen=score(truth, sign, pred, np.zeros_like(truth, bool)),
                  direct=score(truth, sign, pred, criteria['structural'] > EPS))
    for pct in (25, 50, 75):
        result[f'withhold_{pct}'] = {
            name: score(truth, sign, pred, top(values, pct/100))
            for name, values in criteria.items()}
    # Retain the per-origin scores needed to audit denominators and tie handling.
    result['cells'] = dict(indices=np.argwhere(active).tolist(), oracle_margin=truth.tolist(),
                           oracle_sign=sign.tolist(), predicted_J=pred.tolist(),
                           **{key: val.tolist() for key, val in criteria.items()})
    return result


def forecast(model, data):
    hist, w, y = data
    with torch.no_grad():
        return predict(model, hist, w, 12)[:, [h-1 for h in HORIZONS]] - y[:, [h-1 for h in HORIZONS]]


def rmse(errors):
    val = float(errors.square().mean().sqrt())
    if not np.isfinite(val):
        raise ArithmeticError('invalid RMSE')
    return val


def run():
    torch.set_num_threads(1)
    start = time.monotonic()
    training = simulate(42701, 2048)
    validation = simulate(42702, 64)
    test, (origin, order) = simulate(42703, 128, reference=True)
    hist, w, y = test
    teacher = Teacher()
    torch.testing.assert_close(predict(teacher, origin, w, 12), y, rtol=0, atol=1e-8)
    oracle, checks = game(teacher, origin, w, order)
    for a in (-BOUND, BOUND):
        altered, _ = game(teacher, origin, w, order, a)
        np.testing.assert_allclose(altered[..., 1], oracle[..., 1]+a*oracle[..., 2], atol=1e-8, rtol=0)
    candidates, rows = {}, []
    for seed in range(10, 18):
        row = dict(seed=seed)
        rows.append(row)
        try:
            student = fit(seed, training)
            row['validation_rmse'] = rmse(forecast(student, validation))
            candidates[seed] = student
        except ArithmeticError as err:
            row['failure'] = str(err)
        elapsed = time.monotonic() - start
        print(f'Seed {seed}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
        if elapsed*8/(seed-9) >= 890:
            raise RuntimeError('Local time limit: stop before the next fit')
    if not candidates:
        raise RuntimeError(f'All fits failed: {rows}')
    gate = 1.5*min(row['validation_rmse'] for row in rows if 'validation_rmse' in row)+.01
    eligible = [row for row in rows if row.get('validation_rmse', np.inf) <= gate]
    results = dict(seeds=rows, validation_limit=gate, oracle_checks=checks,
                   admitted=[row['seed'] for row in eligible],
                   torch=torch.__version__, numpy=np.__version__,
                   hashes={p: hashlib.sha256(Path(__file__).with_name(p).read_bytes()).hexdigest()
                           for p in ('evaluate_v4b2.py', 'PREREG_v4b2.md', 'models.py', 'evaluate.py')})
    if len(eligible) < 2:
        return results
    fits, errors = [], []
    for row in eligible:
        model = candidates[row['seed']]
        err = forecast(model, test)
        row['test_rmse'] = rmse(err)
        phi, row['checks'] = game(model, hist, w, order)
        fits.append(phi)
        errors.append(err)
    results['ensemble_rmse'] = rmse(torch.stack(errors).mean(0))
    results.update(screens(oracle, np.stack(fits), order))
    return results


if __name__ == '__main__':
    result = run()
    print(json.dumps(result, allow_nan=False))
    if not result.get('evaluable'):
        raise SystemExit('Insufficient admitted models or resolved cases')
