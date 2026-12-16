"""Release-conditioned IA-HLN. The solver and encoder see no unreported margins."""
import json
from pathlib import Path
import sys

import numpy as np
import torch as t

from intervals import support

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT/'settings.json').read_text())
sys.path.insert(0, str(ROOT.parent/'ia-hln-pilot'))
from iahln import IAHLN, decode


def rates(a):
    e, u, i = a.sum(-2).unbind(-1)
    p = 100*(e+u)/(e+u+i)
    return t.stack((p, 100*e/(e+u+i), 100*u/(e+u)), -1)


def examples(clean, partial, keys):
    h = np.array([[clean[c, q-l] for l in (4,3,2)] for c,q in keys])
    v = np.array([clean[c,q-1] if (c,q-1) in clean else partial[c,q-1] for c,q in keys])
    y = rates(t.tensor(np.array([clean[k] for k in keys])))
    return h, v, y


def bank(partial):
    return np.array([np.isnan(partial[k]) for k in sorted(partial) if k[1]<2015*4])


def inputs(history, visible, quarter=None, slack=1.):
    """All counts in thousands. No labels, true current margins or latent cells."""
    h, v = t.tensor(history), t.tensor(visible)
    previous = h[:, -1]
    proxy = previous.sum(1)
    total = proxy.sum(1)
    missing = v.isnan()
    count = missing.sum((1,2))
    complete = count == 0
    empty = count == 9
    fixed = v.nan_to_num()
    delta = CFG['row_slack_thousands']*slack
    tol = CFG['total_slack_fraction']*slack
    totals = total[:, None]*v.new_tensor([1-tol, 1+tol])
    lower, upper = (proxy-delta).clamp_min(0), proxy+delta
    lower[:, 2], upper[:, 2] = 0., totals[:, 1]
    lower[complete] = upper[complete] = fixed[complete].sum(2)
    totals[complete] = lower[complete].sum(1, keepdim=True)
    _, _, valid = support(t.zeros_like(v), v, lower, upper, totals)
    active = valid & ~empty

    # Previous cell carry is only a predictor, never an input constraint.
    # Discard the current release for the fallback on incompatible observations.
    fill = t.where(missing, previous, fixed)
    fill = t.where(active[:,None,None], fill, previous)
    series = t.cat((h, fill[:,None]), dim=1)
    levels = rates(series)
    diffs = (series.sum(3)-series.sum(2))[:, :, :2]/series.sum((2,3))[:, :, None]
    q = t.zeros(len(v), dtype=t.long) if quarter is None else t.as_tensor(quarter)
    season = t.eye(4)[q % 4]
    flags = v.new_zeros(len(v), 4, 9)
    flags[:, -1] = t.where(valid[:,None], missing.flatten(1).double(), 1.)
    x = t.cat([(levels-v.new_tensor([60,55,10]))/10, 100*diffs,
               season[:,None].expand(-1,4,-1), flags], dim=-1)
    prev = levels[:, -2]
    features = t.cat([v.new_ones(len(v),1), season[:,1:], prev[:,[0,2]],
                      (levels[:,0]-prev)[:,[0,2]], (levels[:,-1]-prev)[:,[0,2]],
                      (~active)[:,None].double()], 1)
    return dict(x=x, design=features, ref=prev, total=total, previous=previous,
                visible=v, lower=lower, upper=upper, totals=totals, active=active,
                feasible=valid, missing=count)


def anchor(d, y=None, beta=None):
    if beta is None:
        beta = t.linalg.lstsq(d['design'], y-d['ref'], driver='gelsd').solution
        d['beta'] = beta
    raw = d['ref'] + d['design'] @ beta
    return decode(raw, raw.new_zeros(len(raw)), 'exact')


class Model(IAHLN):
    """Four conditional impulse gains for net EU, UI, IE and gross mobility."""
    def __init__(self, encoder, arm):
        super().__init__(18, encoder, arm)
        self.register_buffer('contrast', t.tensor([
            [[0,1,0],[-1,0,0],[0,0,0]], [[0,0,0],[0,0,1],[0,-1,0]],
            [[0,0,-1],[0,0,0],[1,0,0]], [[0,1,1],[1,0,1],[1,1,0]]
        ], dtype=t.float64))

    def dynamics_for(self, d):
        j, r, a, inv = self.dynamics()
        n = len(d['x'])
        if self.arm in ('free','static'):
            return a.expand(n,4,4), inv.expand(n,4,4)
        # Condition on release geometry, never on the hidden answers.
        g = CFG['damping']*d['missing'].double()/9
        eye = t.eye(4)
        half = (j-r-g[:,None,None]*eye)/2
        inv = t.linalg.solve(eye-half, eye.expand(n,4,4))
        return inv @ (eye+half), inv

    def forward(self, d):
        h = self.encode(d['x'])
        a, inv = self.dynamics_for(d)
        state = h.new_zeros(len(h), 4, 1)
        for pulse in self.observable(h).unbind(1):
            state = a @ state + inv @ (.1*pulse.unsqueeze(-1))
        raw = d['base'] + state[:, :3, 0]
        raw = t.where(d['feasible'][:,None], raw, d['base'])
        row = t.eye(4)[2:3].expand(len(h),1,4)
        kernels = []
        for _ in range(4):
            kernels.append((row @ inv).squeeze(1))
            row = row @ a
        gains = (self.port(h)*t.stack(kernels[::-1],1)).sum(-1)*.1
        if self.arm == 'no_flow':
            gains = gains*0
        w = t.einsum('ni,ijk->njk', gains, self.contrast)*100/d['total'][:,None,None]
        low, high, valid = support(w, d['visible'], d['lower'], d['upper'], d['totals'])
        center = (w*d['previous']).sum((1,2))
        active = d['active'] & (self.arm != 'no_flow')
        lo = t.where(active, low-center, 0.)
        hi = t.where(active, high-center, 0.)
        observed = (w*(d['visible']-d['previous']).nan_to_num()).sum((1,2))
        # Closest-to-zero admissible shift. No orientation asserted across zero.
        effect = lo.relu()-(-hi).relu()
        return dict(pred=decode(raw, effect, 'exact'), raw=raw, lo=lo, hi=hi, w=w,
                    observed=t.where(active, observed, 0.), effect=effect,
                    active=active, feasible=valid)


def loss(o, y, arm):
    def mse(p):
        return (p-y).square().mean(1)
    observed = mse(o['pred'])
    worst = t.maximum(*(mse(decode(o['raw'], o[k], 'exact')) for k in ('lo', 'hi')))
    alpha = 0 if arm == 'plain' else CFG['worst_weight']
    return ((1-alpha)*observed + alpha*worst).mean()
