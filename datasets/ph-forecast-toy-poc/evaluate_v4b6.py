"""v4b.6 — paired port interventions with scalar-only neural estimation."""
import json
import sys
import time

import numpy as np
import torch

import evaluate_v4b5 as old
from evaluate_v4b5 import fine, prev, src

ARMS = ('main', 'swap', 'rotate')
AXIS = np.array([1.1, .65])
GAIN = np.array([.9, -.6])
SLOTS = {arm: [1, 0, 2, 3] if arm == 'swap' else [0, 1, 2, 3] for arm in ARMS}


class Plant(src.Dynamics):
    """Only the simulator has access to the latent trajectory."""
    def __init__(self, arm, seed=None):
        super().__init__()
        self.slots = SLOTS[arm]
        if seed is None:
            self.omega = .35
            self.offset = np.array([.58, .58])
            self.amplitude = .15
            self.axes = np.array([[2., 1.], [-1., 2.]])
            self.ports = src.PORTS.copy()
        else:
            target = prev.System(seed)
            self.omega, self.offset, self.ports = target.omega, target.offset, target.ports
            self.amplitude, self.axes = .12, 2*target.directions
        if arm == 'rotate':
            u, v = self.ports[1]
            self.ports[1] = v, -u

    def alignment(self):
        q = np.array([1., 0.]) + .18*AXIS
        return float(abs(q @ self.ports[1]) / (np.linalg.norm(q)*np.linalg.norm(self.ports[1])))

    def fields(self, z, w):
        r = torch.from_numpy(self.offset) + self.amplitude*torch.tanh(z @ torch.from_numpy(self.axes.T))
        gain = 1 + .2*torch.tanh(.9*z[:, :1]-.6*z[:, 1:])
        return self.omega*src.rotate(z), r*z, gain*(w @ torch.from_numpy(self.ports[self.slots]))

    def decode(self, x):
        return x[:, 0] + .18*torch.tanh(1.1*x[:, 0]+.65*x[:, 1])

    def advance(self, x, force):
        z = x
        for _ in range(60):
            r = self.offset + self.amplitude*np.tanh(z @ self.axes.T)
            rotation = self.omega*np.stack((-z[..., 1], z[..., 0]), -1)
            g = (1+.2*np.tanh(z @ GAIN))[..., None]*force
            mid = x + .25*(rotation - r*z + g)
            if np.max(abs(mid-z)) < 1e-13:
                return 2*mid-x, z, rotation, -r*z, g
            z = mid
        raise ArithmeticError('oracle midpoint did not converge')


def readout(x):
    return x[..., 0]+.18*np.tanh(x @ AXIS)


def generate(plant, seed, n):
    rng = np.random.default_rng(seed)
    state = rng.uniform(-.6, .6, (n, 2))
    past = rng.uniform(-1., 1., (n, 6, 4))
    w = rng.uniform(-1., 1., (n, 4))*np.resize(prev.LEVELS, n)[:, None]
    ys = []
    for month in range(18):
        force = (past[:, month] if month < 6 else w) @ plant.ports
        for _ in range(2):
            state = plant.advance(state, force)[0]
        if month == 5:
            origin = state
        ys.append(readout(state))
    y = np.stack(ys, axis=1)
    history = np.column_stack((y[:, :6], past[:, :, plant.slots].reshape(n, -1)))
    data = tuple(torch.from_numpy(a) for a in (history, w[:, plant.slots], y[:, 6:]))
    order = np.stack([rng.permutation(4) for _ in range(n)])
    return data, torch.from_numpy(origin), order


class Student(src.Student):
    def __init__(self, arm):
        super().__init__()
        self.slots = SLOTS[arm]
        self.encoder = src.mlp([30, 24, 16, 2])
        self.decoder = src.mlp([2, 12, 1])
        self.gains = src.mlp([2, 12, 4])

    def initial(self, history):
        skip = torch.stack((history[:, 5], torch.zeros_like(history[:, 5])), 1)
        return skip + self.encoder(history)

    def decode(self, x):
        return x[:, 0] + .3*self.decoder(x).squeeze(-1).tanh()

    def fields(self, z, w):
        return super().fields(z, w*(1+.25*self.gains(z).tanh()))


def predict(net, history, w, months):
    x, out = net.initial(history), []
    net.reset_month()
    for _ in range(months):
        for _ in range(2):
            x, _ = net.substep(x, w, src.DT)
        out.append(net.decode(x))
    if net.month_conv_min < 1:
        raise ArithmeticError('nonconvergent forecast')
    return torch.stack(out, 1)


def fit(arm, seed, train, validation):
    torch.manual_seed(seed)
    net = Student(arm)
    opt = torch.optim.Adam(net.parameters(), lr=.01)
    for step in range(300):
        if step == 225:
            opt.param_groups[0]['lr'] = .003
        idx = torch.randint(len(train[0]), (64,))
        history, w, y = (a[idx] for a in train)
        opt.zero_grad()
        loss = (predict(net, history, w, 6)-y[:, :6]).square().mean()
        loss.backward()
        opt.step()
    net.eval().requires_grad_(False)
    error = predict(net, *validation[:2], 12)-validation[2]
    return net, src.rmse(error[:, [0, 5, 11]])


@torch.no_grad()
def gradient(net, x, xp):
    mid, dx = (x+xp)/2, xp-x
    with torch.enable_grad():
        q, = torch.autograd.grad(net.decode(mid.requires_grad_()).sum(), mid)
    norm = dx.square().sum(-1)
    diff = net.decode(xp)-net.decode(x)-(q*dx).sum(-1)
    return q + dx*torch.where(norm > 1e-24, diff/norm.clamp_min(1e-24), 0.)[:, None]


@torch.no_grad()
def game(net, inputs, w, order):
    """Output, signed J, signed -R, forcing and four signed J slopes."""
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    masks = bits[:, np.argsort(order, axis=1)][:, :, net.slots]
    paths = (w[None]*torch.from_numpy(masks)).reshape(-1, 4)
    x0 = net.initial(inputs) if isinstance(net, Student) else inputs
    x = x0.repeat(16, 1)
    acc = torch.zeros(len(x), 7)
    shots = []
    for step in range(1, 25):
        xp, aux = net.substep(x, paths, src.DT, collect=True)
        if float(aux['converged_frac']) < 1:
            raise ArithmeticError('nonconvergent game')
        z, dx = (x+xp)/2, xp-x
        j, r, g = net.fields(z, paths)
        q = gradient(net, x, xp)
        fine.check(aux['res_norm'].numpy(), 0.)
        fine.check(((xp.square()-x.square()).sum(1)/2-src.DT*(z*(g-r)).sum(1)).numpy(), 0.)
        fine.check((net.decode(xp)-net.decode(x)-(q*dx).sum(1)).numpy(), 0.)
        fine.check((q*(dx-src.DT*(j-r+g))).sum(1).numpy(), 0.)
        weights = prev.gates(z.numpy(), fine.AXIS)
        slopes = torch.from_numpy(np.concatenate([weights[k] for k in prev.FAMILIES], -1))
        acc[:, :3] += src.DT*torch.stack([(q*f).sum(1) for f in (j, -r, g)], 1)
        acc[:, 3:] += src.DT*slopes*(q*src.rotate(z)).sum(1, keepdim=True)
        x = xp
        if step in (2, 12, 24):
            snap = torch.cat((net.decode(x)[:, None], acc), 1).reshape(16, len(w), 8)
            fine.check(snap[..., 0].numpy()-net.decode(x0).numpy(), snap[..., 1:4].sum(-1).numpy())
            shots.append(snap)
    values = torch.stack(shots, 2).numpy()
    phi = src.exact_shapley(values.__getitem__, 4).swapaxes(0, 1)
    fine.check(phi.sum(1), values[-1]-values[0])
    fine.check(phi[..., 0], phi[..., 1:4].sum(-1))
    radius = src.BOUND*np.maximum.reduce([abs(phi[..., 4]), abs(phi[..., 5:7]).sum(-1), abs(phi[..., 7])])
    return phi[..., :4], np.stack((phi[..., 1]-radius, phi[..., 1]+radius), -1), values[-1, ..., 0]


def reference(plant, origin, w, order):
    """Oracle: explicit U corners, analytic readout gradient, permutation SHAP."""
    physical = w.numpy()[:, np.argsort(plant.slots)]
    cols = (physical[..., None]*plant.ports)[np.arange(len(w))[:, None], order]
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    force = np.einsum('mk,nkj->mnj', bits, cols)
    x = np.broadcast_to(origin.numpy(), force.shape)
    acc, snaps = 0., []
    for step in range(1, 25):
        xp, z, j, drag, g = plant.advance(x, force)
        dx = xp-x
        q = np.array([1., 0.]) + .18*(1-np.tanh(z @ AXIS)**2)[..., None]*AXIS
        denom = (dx*dx).sum(-1)
        num = readout(xp)-readout(x)-(q*dx).sum(-1)
        q += dx*np.divide(num, denom, out=np.zeros_like(num), where=denom > 1e-24)[..., None]
        gates = prev.gates(z, fine.AXIS)
        parts = [(q*f).sum(-1, keepdims=True) for f in (j, drag, g)]
        rotation = (q[..., 1]*z[..., 0]-q[..., 0]*z[..., 1])[..., None]
        for gate in gates.values():
            parts.append(parts[0] + rotation*(gate @ prev.corners(gate.shape[-1]).T))
        acc = acc + src.DT*np.concatenate(parts, -1)
        x = xp
        if step in (2, 12, 24):
            snaps.append(np.concatenate((readout(x)[..., None], acc), -1))
    values = np.stack(snaps, 2)
    phi = prev.order_average(values.reshape(16, -1)).reshape(4, *values.shape[1:]).swapaxes(0, 1)
    corners = phi[..., 4:]
    return phi[..., :4], np.stack((corners.min(-1), corners.max(-1)), -1)


def diagnose(eligible, fits, truth, direct):
    signs = old.consensus(fits)
    release = eligible & (signs != 0)
    conflict = (fits.min(0) < -src.EPS) & (fits.max(0) > src.EPS)
    result = old.tally(eligible, release, signs, truth)
    result.update(conflict=int((eligible & conflict).sum()),
                  dead_zone=int((eligible & ~release & ~conflict).sum()),
                  material=int((eligible & (abs(truth) > src.EPS)).sum()),
                  abs_direct_sum=float(abs(direct[eligible]).sum()))
    return result


def evaluate(arm, models, i):
    plant = Plant(arm, 46800+i)
    (history, w, y), origin, order = generate(plant, 46900+i, 128)
    active = src.active_cells(order)
    games = [game(model, history, w, order) for model in models]
    phis = np.stack([g[0] for g in games])
    bounds = fine.hull([g[1] for g in games])[active]
    fine_sign = fine.signs(bounds)
    fits = phis[:, active, :]
    internal = fits[..., 1]+fits[..., 2]
    choice = old.choose(fine_sign, fits[..., 1], fits[..., 2], fits[..., 3])
    eligible = choice['eligible']
    budget = np.count_nonzero(choice['internal'])
    proxies = dict(magnitude=internal.mean(0), negative_port=-fits[..., 3].mean(0),
                   output=fits[..., 0].mean(0))
    reports = {k: old.matched(values, eligible, budget) for k, values in proxies.items()}

    oracle, endpoints = reference(plant, origin, w, order)
    verify, corners, yy = game(plant, origin, w, order)
    fine.check(oracle, verify)
    fine.check(endpoints, corners)
    fine.check(yy, y[:, [0, 5, 11]].numpy())
    fine.check(oracle[~active], 0.)
    ref = oracle[active]
    truth, direct = ref[:, 1]+ref[:, 2], ref[:, 3]
    methods = dict(internal=diagnose(eligible, internal, truth, direct),
                   pair=old.tally(eligible, choice['pair'],
                                  np.column_stack((choice['internal'], choice['external'])),
                                  np.column_stack((truth, direct))))
    for key, (sign, keep) in reports.items():
        methods[key] = old.tally(eligible, keep, sign, truth)
    port = np.broadcast_to(order[..., None], active.shape)[active]
    horizon = np.nonzero(active)[2]
    subsets = {f'port_{k+1}': port == k for k in range(3)}
    subsets.update({f'month_{h}': horizon == k for k, h in enumerate(src.HORIZONS)})
    strata = {key: diagnose(eligible & mask, internal, truth, direct) for key, mask in subsets.items()}
    null = old.consensus(phis[:, ~active, 1]+phis[:, ~active, 2])
    released = choice['internal'] != 0
    mae = abs(internal.mean(0)-truth)
    forecast = np.mean([g[2] for g in games], axis=0)
    row = dict(alignment=plant.alignment(), methods=methods, strata=strata,
               fine=fine.counts(endpoints[active], fine_sign, bounds),
               null_signs=int(np.count_nonzero(null)), null_cells=null.size,
               rmse=float(np.sqrt(np.mean((forecast-yy)**2))),
               internal_mae=float(mae[released].mean()) if released.any() else None,
               output_mae=float(np.mean(abs(fits[..., 0].mean(0)-ref[:, 0]))))
    port2 = port == 1
    correct = choice['internal']*truth > src.EPS
    return row, eligible[port2], correct[port2]


def summarize(rows):
    def avg(values):
        return old.interval(values)
    summary = {}
    for arm in ARMS:
        records = [r[arm] for r in rows]
        results = {key: avg([r[key] for r in records])
                   for key in ('rmse', 'alignment', 'output_mae', 'internal_mae')}
        for rule in records[0]['methods']:
            results[rule] = {k: avg([r['methods'][rule][k] for r in records])
                             for k in ('coverage', 'recovery', 'unsupported')}
        for rule in ('magnitude', 'negative_port', 'output'):
            pairs = [(r['methods'][rule]['unsupported'], r['methods']['internal']['unsupported'])
                     for r in records]
            results[rule]['gain'] = avg([a-b for a, b in pairs if None not in (a, b)])
        results['ports'] = [avg([r['strata'][f'port_{k}']['recovery'] for r in records])
                            for k in (1, 2, 3)]
        if arm != 'main':
            results['port2_delta'] = avg([r[arm]['strata']['port_2']['recovery'] -
                                          r['main']['strata']['port_2']['recovery'] for r in rows])
            results['port2_common_delta'] = avg([r[arm]['paired']['delta'] for r in rows])
        summary[arm] = results
    return summary


def run():
    torch.set_num_threads(1)
    start = time.monotonic()
    models, validation = {}, {}
    for arm in ARMS:
        plant = Plant(arm)
        train = generate(plant, 46701, 2048)[0]
        val = generate(plant, 46702, 64)[0]
        models[arm], validation[arm] = [], []
        for seed in range(20, 26):
            model, err = fit(arm, seed, train, val)
            models[arm].append(model)
            validation[arm].append(err)
            elapsed = time.monotonic()-start
            projected = elapsed*18/sum(map(len, models.values())) + 120
            print(f'{arm} {seed}: {elapsed:.1f}s cumulative, {projected:.1f}s projected',
                  file=sys.stderr, flush=True)
            if projected > 900:
                raise RuntimeError('local pilot exceeds budget')
    rows = []
    for i in range(12):
        row = {'system': i}
        for arm in ARMS:
            row[arm], eligible, correct = evaluate(arm, models[arm], i)
            if arm == 'main':
                base, ok = eligible, correct
            else:
                common = base & eligible
                main_count, alt_count = int(ok[common].sum()), int(correct[common].sum())
                row[arm]['paired'] = dict(n=int(common.sum()), main=main_count, control=alt_count,
                                          delta=old.ratio(alt_count-main_count, int(common.sum())))
        rows.append(row)
        elapsed = time.monotonic()-start
        print(f'System {i}: {elapsed:.1f}s cumulative', file=sys.stderr, flush=True)
        if elapsed > 885:
            raise RuntimeError('local pilot budget reached')
    files = ('PREREG_v4b6.md', 'evaluate_v4b6.py', 'evaluate_v4b5.py', 'evaluate_v4b4.py',
             'evaluate_v4b3.py', 'evaluate_v4b2.py', 'test_v4a.py', 'models.py', 'evaluate.py')
    return dict(validation_rmse=validation, systems=rows, summary=summarize(rows),
                hashes={name: prev.digest(name) for name in files})


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
