"""Extend the frozen first-pilot network at the embedding, without changing its parameters."""
from copy import deepcopy
from pathlib import Path
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / 'peer-coherence-pilot'
sys.path.insert(0, str(PREVIOUS))
import networks
import panel

FACTORS = ('base', 'Q', 'I', 'E', 'QI', 'QE', 'IE', 'QIE')
OFFSET = 4 + len(panel.SURVEYS)


def encode(data, keys, h, context, columns):
    """Return [target quarter | country | lagged economic values | observation masks]."""
    n = len(columns)
    out = np.zeros((len(keys), 8, OFFSET + 2*n), dtype=np.float32)
    countries = list(panel.SURVEYS)
    for row, (country, target) in zip(out, keys, strict=True):
        row[:, target % 4] = 1
        row[:, 4 + countries.index(country)] = 1
        for j, t in enumerate(range(target-h-7, target-h+1)):
            if data[country][t][1] or t-1 not in data[country]:
                continue
            values = context[country, t-1]
            for k, (name, value) in enumerate(zip(columns, values, strict=True)):
                if value is None:
                    continue
                if not np.isfinite(value):
                    raise ValueError('Invalid context value')
                center, scale = (25, 25) if name == 'advanced_pct' else (0, 10)
                row[j, OFFSET+k] = min(3, max(-3, (value-center)/scale))
                row[j, OFFSET+n+k] = 1
    return out


def activate(raw, scenario, columns):
    """Keep capacity and optimization fixed, switching only observed information."""
    result = raw.copy()
    factors, _, detail = scenario.partition('_')
    if 'Q' not in factors:
        result[:, :, :4] = 0
    if 'I' not in factors:
        result[:, :, 4:OFFSET] = 0
    if not detail and 'E' not in factors:
        result[:, :, OFFSET:] = 0
    if detail:
        if detail != 'masks' and detail not in columns:
            raise ValueError(detail)
        for k, name in enumerate(columns):
            if detail != name:
                result[:, :, OFFSET+k] = 0
    return result


class Conditional(torch.nn.Module):
    """The prior encoder, head and accounting map plus a bias-free linear context adapter."""
    def __init__(self, kind, size):
        super().__init__()
        self.backbone = networks._Forecaster(kind)
        self.adapter = torch.nn.Linear(size, self.backbone.embed.out_features, bias=False)
        torch.nn.init.zeros_(self.adapter.weight)

    def forward(self, x, context, arm):
        shift = self.adapter(context)
        hook = self.backbone.embed.register_forward_hook(lambda layer, args, value: value + shift)
        try:
            return self.backbone(x, arm)
        finally:
            hook.remove()


def fit(kind, arm, seed, train, validation, test_x, features, epochs, penalty):
    """Same fixed budget, training loss, and validation checkpoint rule as the frozen pilot."""
    x, y, weights = networks._split(*train, 'train')
    vx, vy, vw = networks._split(*validation, 'validation')
    tx = networks._tensor(test_x, (len(test_x),8,3), 'test')
    width = features[0].shape[-1]
    z, vz, tz = [networks._tensor(a, (len(b),8,width), 'context')
                 for a,b in zip(features, (x,vx,tx), strict=True)]
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model = Conditional(kind, width)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.005, weight_decay=0.01)
    log, best = [], float('inf')
    for epoch in range(1, epochs+1):
        model.train()
        optimizer.zero_grad()
        prediction = model(x,z,arm)
        loss = networks._supervised(prediction,y,weights)
        if arm == 'C2':
            p,e,u = prediction.unbind(-1)
            loss = loss + penalty*(weights @ (e-p*(1-u/100)).square())
        loss.backward()
        optimizer.step()
        model.eval()
        with torch.no_grad():
            value = networks._supervised(model(vx,vz,arm),vy,vw).item()
        if not np.isfinite([value,loss.item()]).all():
            raise FloatingPointError('Non-finite objective')
        log.append(dict(epoch=epoch, loss=loss.item(), val_loss=value, selected=False))
        if value < best:
            best, which, state = value, epoch, deepcopy(model.state_dict())
    log[which-1]['selected'] = True
    model.load_state_dict(state)
    with torch.no_grad():
        prediction = model(tx,tz,arm).numpy().astype(np.float64)
    if arm == 'C3':
        prediction[:,1] = prediction[:,0]*(1-prediction[:,2]/100)
    return prediction,log
