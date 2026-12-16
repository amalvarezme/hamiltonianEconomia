"""Matched CPU forecasters and accounting reconciliation for the pilot."""

from copy import deepcopy

import numpy as np
import torch
from torch import nn


def reconcile(pred):
    """Project each (P, E, U) row onto the bounded accounting surface in pp."""
    rates = np.asarray(pred, dtype=np.float64)
    if rates.ndim != 2 or rates.shape[1] != 3 or not np.isfinite(rates).all():
        raise ValueError("pred must be a finite (n, 3) array")
    result = np.empty_like(rates)
    for i, (a, b, u) in enumerate(rates / 100):
        # Write t=1-U/100 and c=1-u. At fixed t the best participation
        # fraction is q=clip((a+b*t)/(1+t²), 0, 1).
        c = 1 - u
        # Interior q: clear the denominator in the reduced derivative.
        roots = np.polynomial.polynomial.polyroots(
            [-c - a * b, 1 + a * a - b * b, -2 * c + a * b, 2, -c, 1]
        )
        # At q=0 or q=1 the reduced derivative has a linear zero.
        # Branch transitions have continuous derivatives (the unconstrained
        # derivative w.r.t. q is zero there), so no extra candidates are needed.
        t = np.r_[0, 1, c, (b + c) / 2, roots.real[np.abs(roots.imag) < 1e-8]]
        t = t[(t >= 0) & (t <= 1)]
        q = np.clip((a + b * t) / (1 + t * t), 0, 1)
        j = np.argmin((q - a) ** 2 + (q * t - b) ** 2 + (t - c) ** 2)
        p, unemployment = 100 * q[j], 100 * (1 - t[j])
        result[i] = p, p * (1 - unemployment / 100), unemployment
    return result


class _Forecaster(nn.Module):
    """Use the same backbone, head, and initialization for all training arms."""

    def __init__(self, kind):
        super().__init__()
        width = 16
        self.register_buffer("center", torch.tensor([50., 50., 10.]))
        self.register_buffer("scale", torch.tensor([20., 20., 10.]))
        self.embed = nn.Linear(6, width)
        if kind == "GRU":
            self.encoder = nn.GRU(width, width, batch_first=True)
            self.position = None
        else:
            self.encoder = nn.TransformerEncoderLayer(
                width, 2, dim_feedforward=32, dropout=0.0, activation="gelu",
                batch_first=True,
            )
            self.position = nn.Parameter(torch.empty(8, width))
            nn.init.normal_(self.position, std=0.02)
        self.head = nn.Linear(width, 3)
        nn.init.normal_(self.head.weight, std=0.01)
        nn.init.zeros_(self.head.bias)

    def forward(self, x, arm):
        anchor = x[:, -1]
        tokens = self.embed(torch.cat(((x - self.center) / self.scale,
                                       (x - anchor[:, None, :]) / 5), dim=-1))
        if self.position is None:
            states, _ = self.encoder(tokens)
        else:
            states = self.encoder(tokens + self.position)
        delta = self.head(states[:, -1])
        if arm != "C3":
            return (anchor + delta).clamp(0, 100)

        # Orthogonally project the proposed delta onto the linearized surface
        # at the anchor, so all three head channels inform the exact forecast.
        # Recompute E from the bounded P and U to account for anchor mismatch
        # and the bilinear term omitted by the tangent step.
        dp, de, du = delta.unbind(dim=-1)
        a, b = 1 - anchor[:, 2] / 100, -anchor[:, 0] / 100
        correction = (de - a * dp - b * du) / (1 + a.square() + b.square())
        p = (anchor[:, 0] + dp + a * correction).clamp(0, 100)
        u = (anchor[:, 2] + du + b * correction).clamp(0, 100)
        return torch.stack((p, p * (1 - u / 100), u), dim=-1)


def _tensor(values, shape, name):
    values = np.ascontiguousarray(values, dtype=np.float32)
    if values.shape != shape or not np.isfinite(values).all():
        raise ValueError(f"{name} must be a finite array of shape {shape}")
    return torch.from_numpy(values)


def _split(x, y, weights, split):
    n = len(x)
    x = _tensor(x, (n, 8, 3), f"{split}_x")
    y = _tensor(y, (n, 3), f"{split}_y")
    w = _tensor(weights, (n,), f"{split}_weights")
    if n == 0 or (w < 0).any() or abs(w.sum().item() - 1) > 1e-6:
        raise ValueError(f"{split}_weights must be nonnegative and sum to one")
    return x, y, w


def _supervised(pred, target, weights):
    return weights @ (pred - target).square().mean(dim=-1)


def fit_predict(kind, arm, seed, x, y, weights, val_x, val_y, val_weights, test_x,
                epochs, penalty):
    """Return float64 test forecasts in pp and the complete validation history."""
    if kind not in ("GRU", "Transformer") or arm not in ("C0", "C2", "C3"):
        raise ValueError("kind must be GRU or Transformer; arm must be C0, C2, or C3")
    if epochs < 1 or not np.isfinite(penalty) or penalty < 0:
        raise ValueError("epochs must be positive and penalty finite and nonnegative")
    x, y, weights = _split(x, y, weights, "train")
    val_x, val_y, val_weights = _split(val_x, val_y, val_weights, "val")

    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(int(seed))
        model = _Forecaster(kind)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.005, weight_decay=0.01)
    history = []
    best_loss = float("inf")
    for epoch in range(1, epochs + 1):
        model.train()
        optimizer.zero_grad()
        pred = model(x, arm)
        loss = _supervised(pred, y, weights)
        if arm == "C2":
            p, e, u = pred.unbind(dim=-1)
            loss = loss + penalty * (weights @ (e - p * (1 - u / 100)).square())
        loss.backward()
        optimizer.step()

        model.eval()
        with torch.no_grad():
            val_loss = _supervised(model(val_x, arm), val_y, val_weights).item()
        history.append(dict(epoch=epoch, loss=loss.item(), val_loss=val_loss, selected=False))
        if not np.isfinite([loss.item(), val_loss]).all():
            raise FloatingPointError(f"nonfinite loss at epoch {epoch}")
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch
            checkpoint = deepcopy(model.state_dict())

    model.load_state_dict(checkpoint)
    history[best_epoch - 1]["selected"] = True
    with torch.no_grad():
        test = _tensor(test_x, (len(test_x), 8, 3), "test_x")
        pred = model(test, arm).numpy().astype(np.float64)
    if arm == "C3":
        # Keep the same exact identity in the exported precision.
        pred[:, 1] = pred[:, 0] * (1 - pred[:, 2] / 100)
    return pred, history
