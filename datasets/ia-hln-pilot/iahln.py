"""Identification-aware dual-input residual network for quarterly labour rates."""
import torch as t
from torch import nn


class IAHLN(nn.Module):
    """Signs enter linearly, never as encoder features or as transition parameters."""

    def __init__(self, features, encoder, arm):
        super().__init__()
        self.arm = arm
        self.recurrent = encoder == 'gru'
        self.embed = nn.Linear(features, 8)
        self.position = nn.Parameter(.02 * t.randn(1, 8, 8))
        self.encoder = (nn.GRU(8, 8, batch_first=True) if self.recurrent else
                        nn.TransformerEncoderLayer(8, 2, 16, dropout=0., batch_first=True))
        self.observable = nn.Linear(8, 4)
        self.port = nn.Linear(8, 4)
        self.generator = nn.Parameter(.08 * t.randn(4, 4))

    def encode(self, inputs):
        # The whole window precedes the target; attention sees only this window.
        h = self.encoder(self.embed(inputs) + self.position[:, -inputs.size(1):])
        return h[0] if self.recurrent else h

    def dynamics(self):
        raw = self.generator
        j = (raw - raw.T) / 2
        r = t.diag(nn.functional.softplus(raw.diag()))
        eye = t.eye(4, dtype=raw.dtype, device=raw.device)
        if self.arm == 'free':
            return None, None, .5 * eye + raw, eye
        if self.arm == 'damped':
            j = j * 0
        half = (j - r) / 2
        inv = t.linalg.solve(eye - half, eye)
        return j, r, inv @ (eye + half), inv

    def forward(self, inputs, base):
        """Return the zero-port P/E/U forecast and four signed U coefficients in pp."""
        h = self.encode(inputs)
        _, _, a, inv = self.dynamics()
        state = inputs.new_zeros(len(inputs), 4)
        for u in (.1 * self.observable(h)).unbind(1):
            state = state @ a.T + u @ inv.T
        # Propagate a single unit impulse for each date, oldest first in the output.
        row = a.new_tensor([0., 0., 1., 0.])
        response = []
        for _ in range(4):
            response.append(row @ inv)
            row = row @ a
        weights = (.1 * self.port(h[:, -4:]) * t.stack(response[::-1])).sum(-1)
        return base + state[:, :3], weights


def support(weights, signs, known):
    """Exact conditional extrema over the Cartesian product of missing sign choices."""
    mid = (weights * signs * known).sum(-1)
    radius = (weights.abs() * (1 - known)).sum(-1)
    lo, hi = mid - radius, mid + radius
    return lo, hi, lo.relu() - (-hi).relu()


def decode(base, correction, arm):
    p, e, u = base.unbind(-1)
    p = p.clamp(0, 100)
    u = (u + correction).clamp(0, 100)
    e = e.clamp(0, 100) if arm == 'unclosed' else p * (1 - u / 100)
    return t.stack((p.expand_as(u), e.expand_as(u), u), -1)


def objective(base, weights, signs, target, arm, strength):
    """One hidden lag at a time; average its worst endpoint loss, not the signs."""
    shift = (weights * signs).sum(-1)
    observed = (decode(base, shift, arm) - target).square().mean(-1)
    if not strength:
        return observed
    center = shift[:, None] - weights * signs
    endpoints = t.stack((center - weights, center + weights), -1)
    preds = decode(base[:, None, None, :], endpoints, arm)
    errors = (preds - target[:, None, None, :]).square().mean(-1)
    return (1 - strength) * observed + strength * errors.amax(-1).mean(-1)
