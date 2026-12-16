"""Matched seasonal Transformer. No access to target labels during the forward pass."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT/'config.json').read_text())


def configure():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


def smooth(p):
    eps = CFG['smoothing']
    return (p + eps) / (1 + 3*eps)


def inputs(split):
    x = torch.as_tensor(split['x'], dtype=torch.float64)
    period = x.shape[1]
    if x.shape != (len(split['keys']),period,3,3) or period not in (4,12):
        raise ValueError('Expected one native year of lagged E/U/I matrices')
    if not torch.isfinite(x).all() or (x < 0).any() or (x.sum(-1)-1).abs().max()>1e-9:
        raise ValueError('Invalid transition input')
    # The oldest lag corresponds to the target phase, exactly one year before.
    phase = torch.tensor([int(t[-1:] if period==4 else t[-2:])-1 for _,t in split['keys']])
    angles = (phase[:,None]+torch.arange(period))*(2*np.pi/period)
    return x, torch.stack((angles.sin(),angles.cos()),dim=-1).double()


class SeasonalTransformer(nn.Module):
    def __init__(self, period):
        super().__init__()
        width = CFG['width']
        self.embed = nn.Linear(11,width)
        self.position = nn.Parameter(torch.empty(period,width))
        nn.init.normal_(self.position,std=.02)
        self.encoder = nn.TransformerEncoderLayer(width, CFG['heads'], 2*width,
                                                  dropout=0., activation='gelu',batch_first=True)
        self.head = nn.Linear(width,9)
        nn.init.normal_(self.head.weight,std=.01)
        nn.init.zeros_(self.head.bias)

    def forward(self,x,phase):
        tokens = torch.cat((smooth(x).log().flatten(2)/3,phase),dim=-1)
        z = self.encoder(self.embed(tokens)+self.position)[:,-1]
        logits = smooth(x[:,0]).log()+self.head(z).reshape(-1,3,3)
        return logits.softmax(dim=-1), smooth(x.mean(dim=1))


def create(seed, period):
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        return SeasonalTransformer(period).double()


def scoring(split):
    y = torch.as_tensor(split['y'],dtype=torch.float64)
    w = torch.as_tensor(split['weights'],dtype=torch.float64)
    def loss(pred):
        return 100 * (w @ (pred-y).abs().mean((1,2)))
    return loss


def fit(train,val,test,seed,kind,alpha,epochs,transition):
    a,b = inputs(train),inputs(val)
    model = create(seed,a[0].shape[1])
    optimizer = torch.optim.AdamW(model.parameters(),lr=CFG['learning_rate'],
                                  weight_decay=CFG['weight_decay'])
    train_loss,val_loss = scoring(train),scoring(val)
    log,best = [],float('inf')
    for epoch in range(1,epochs+1):
        model.train()
        optimizer.zero_grad()
        objective = train_loss(transition(*model(*a),kind,alpha))
        objective.backward()
        nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        optimizer.step()
        model.eval()
        with torch.no_grad():
            score = val_loss(transition(*model(*b),kind,alpha)).item()
        if not np.isfinite([objective.item(),score]).all():
            raise FloatingPointError('Nonfinite objective')
        log.append(dict(epoch=epoch,train_mae_pp=objective.item(),validation_mae_pp=score,selected=False))
        if score < best:
            best,which,checkpoint = score,epoch,deepcopy(model.state_dict())
    log[which-1]['selected'] = True
    model.load_state_dict(checkpoint)
    with torch.no_grad():
        proposal,ref = model(*inputs(test))
        forecasts = {w:transition(proposal,ref,kind,w).numpy()
                     for w in (CFG['strengths'] if alpha==1. else [alpha])}
    return forecasts,log
