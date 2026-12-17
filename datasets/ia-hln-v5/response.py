"""Paired response experiment, conditional on exactly the same observed releases."""
import math

import torch as t
from torch import nn

from Unemployment_Forecast import cayley, joint

SHAPES = ('cayley', 'tanh', 'softsign')


def direct(shape, k, amplitude, gain):
    x = gain * k
    if shape == 'cayley':
        return amplitude * 2 * x / (1 + x.square())
    if shape == 'tanh':
        return amplitude * t.tanh(2 * x)
    if shape == 'softsign':
        return amplitude * 2 * x / (1 + 2 * x.abs())
    raise ValueError(shape)


def midpoint_args(amplitude, gain):
    zero = t.zeros_like(gain)
    state = t.stack([t.ones_like(gain), zero], dim=1)
    readout = t.stack([zero, amplitude], dim=1)
    return state, t.zeros_like(state), readout, t.zeros_like(state), zero, 2 * gain


def limits(shape, lo, hi, amplitude, gain):
    if shape == 'cayley':
        return cayley.envelope(lo, hi, *midpoint_args(amplitude, gain))
    left = direct(shape, lo, amplitude, gain)
    right = direct(shape, hi, amplitude, gain)
    return t.minimum(left, right), t.maximum(left, right)


class Response(joint.Head):
    """Same historical backbone, two effective head outputs in every arm."""

    def __init__(self, family, shape):
        super().__init__(family, 'joint')
        self.shape = shape
        self.head = nn.Linear(self.head.in_features, 2)

    def context(self, d):
        encoded = self.encoder(self.embed(d['x']) + self.position[:, -3:])
        hidden = (encoded[0] if self.gru else encoded)[:, -1] + self.deviation(d['country'])
        a, g = self.head(hidden).tanh()[d['index']].unbind(dim=1)
        return .1 * a, 4 + 2 * g

    def forward(self, d):
        return limits(self.shape, d['lo'], d['hi'], *self.context(d))


def build(family, shape, seed):
    t.manual_seed(seed)
    return Response(family, shape)


def updated(d, cert):
    return dict(d, lo=t.as_tensor(cert.lo), hi=t.as_tensor(cert.hi), valid=t.as_tensor(cert.valid))


def fit(tr, val, family, shape, seed, epochs=joint.CFG['epochs']):
    model = build(family, shape, seed)
    opt = joint.matched_optimizer(model.parameters())
    error = tr['base'][:, 2] - tr['y'][:, 2]
    log = []
    best = math.inf
    for epoch in range(1, epochs + 1):
        model.train()
        opt.zero_grad()
        low, high = model(tr)
        delta = joint.decision(tr, low, high)
        loss = joint.structural_loss(error, delta, low, high, model.deviation.weight, joint.WORST_WEIGHT)
        loss.backward()
        opt.step()
        model.eval()
        with t.no_grad():
            correction = joint.decision(val, *model(val))
            mae = (joint.forecast(val, correction)[:, 2] - val['y'][:, 2]).abs().mean().item()
        if not math.isfinite(mae) or not math.isfinite(loss.item()):
            raise ValueError("Nonfinite fit")
        log.append(dict(epoch=epoch, objective=loss.item(), val_mae=mae))
        if mae < best:
            best, selected = mae, epoch
            checkpoint = {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(checkpoint)
    return model, selected, log


@t.no_grad()
def score(model, d):
    """Compute outcomes only after locking forecasts; no complete target used by the encoder."""
    lo, hi = model(d)
    delta = joint.decision(d, lo, hi)
    u = joint.forecast(d, delta)[:, 2]
    amplitude, gain = model.context(d)
    issued = delta.abs() > joint.TOL
    known = d['known']
    truth = d['truth'][known]
    effect = direct(model.shape, truth, amplitude[known], gain[known])
    eq_gap = None
    if model.shape == 'cayley' and len(truth):
        independent = cayley.response(truth, *midpoint_args(amplitude[known], gain[known]))
        eq_gap = (independent - effect).abs().max().item()
        if eq_gap > 1e-12:
            raise AssertionError("Midpoint and direct responses disagree")
    erased = (effect.abs() <= joint.TOL) & issued[known]
    reversed_sign = (delta[known] * effect < 0) & issued[known] & ~erased
    if ((erased | reversed_sign) & d['inside'][known]).any():
        raise AssertionError("Compatible completion changed a certified correction")
    if not t.isfinite(u).all():
        raise ValueError("Nonfinite forecast")
    return dict(n=len(u), issued=int(issued.sum()), valid=int(d['valid'].sum()),
                issued_known=int(issued[known].sum()), erasures=int(erased.sum()),
                reversals=int(reversed_sign.sum()), equivalent_gap=eq_gap,
                mae=float((u - d['y'][:, 2]).abs().mean()),
                anchor_mae=float((d['base'][:, 2] - d['y'][:, 2]).abs().mean()))
