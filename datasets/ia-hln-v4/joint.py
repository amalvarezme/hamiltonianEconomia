"""IA-HLN v4: a release-invariant response to normalized residual net circulation."""
import json
from pathlib import Path
import sys

import numpy as np
import torch as t
from torch import nn

import bottleneck
import cayley

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'ia-hln-v3'))
import model_v3 as v3
import releases
from iahln import IAHLN

CFG = json.loads((ROOT/'plan.json').read_text())
TOL = CFG['tolerance']
RING = np.array([[0,1,-1],[-1,0,1],[1,-1,0]])
IDS = {c:i+1 for i,c in enumerate(sorted(releases.PEERS))}


def signed_sum(f):
    return (f*RING).sum((1,2))


def calibrate(a):
    gaps = []
    for (c,q), f in a.items():
        if c in IDS and q<4*CFG['calibration_before'] and (c,q-1) in a:
            prev = a[c,q-1].sum(0)
            gaps.append([*abs(f.sum(1)[:2]-prev[:2]), abs(f.sum()/prev.sum()-1)])
    return np.quantile(gaps, CFG['calibration_q'], axis=0, method='higher')


def limits(last, band):
    prev = last.sum(1)
    total = prev.sum(1,keepdims=True)*np.array([[1-band[2],1+band[2]]])
    low = np.column_stack((np.maximum(prev[:,:2]-band[:2],0),np.zeros(len(prev))))
    high = np.column_stack((prev[:,:2]+band[:2],total[:,1]))
    return low, high, total


def data(a,p,keys,mode,band,beta=None):
    h,v,y = v3.examples(a,p,keys)
    patterns = v3.bank(p)
    z = np.zeros_like(v,dtype=bool)
    if mode=='partial':
        hide = np.broadcast_to(patterns,(len(v),*patterns.shape))
    elif mode=='fit':
        hide = np.stack([z,patterns[np.arange(len(v))%len(patterns)]],1)
    elif mode in ('full','natural','none'):
        hide = (~z if mode=='none' else z)[:,None]
    else:
        raise ValueError(mode)
    idx = np.arange(len(v)).repeat(hide.shape[1])
    shown = np.where(hide.reshape(-1,3,3),np.nan,v[idx])
    cases = [keys[i] for i in idx]
    d = v3.inputs(h[idx],shown,[q for _,q in cases])
    # Identical statistical anchor and carry policy to v3, independent of flow inference.
    base = v3.anchor(d,beta=beta) if beta is not None else d['ref']
    last = h[idx,-1]
    low, high, total = limits(last,band)
    lower, upper, valid = bottleneck.interval(shown,low,high,total)
    actual = v[idx]
    known = np.isfinite(actual).all((1,2))
    rows = actual.sum(2)
    mass = rows.sum(1)
    inside = ((low<=rows)&(rows<=high)).all(1) & (total[:,0]<=mass) & (mass<=total[:,1])
    measured = np.where(known,bottleneck.current(actual),np.nan)
    complete = np.isfinite(shown).all((1,2))
    lower[complete] = upper[complete] = bottleneck.current(shown[complete])
    valid[complete] = True
    inside[complete] = True
    if (inside & (~valid | (measured < lower-TOL) | (measured > upper+TOL))).any():
        raise ValueError('Missed feasible observed cycle')
    if (lower>upper+TOL).any():
        raise ValueError('Reversed interval')
    # Historical inputs are computed with the pending table absent.
    old = v3.inputs(h,np.full_like(v,np.nan),[q for _,q in keys])['x'][:,:3,:9]
    return dict(keys=cases, x=old, index=t.tensor(idx), country=t.tensor([IDS.get(c,0) for c,q in keys]),
                base=base,y=y[idx],lo=t.tensor(np.minimum(lower,upper)),hi=t.tensor(upper),
                valid=t.tensor(valid),inside=t.tensor(inside),known=t.tensor(known),
                truth=t.tensor(measured),actual=actual,shown=shown,last=last,box=(low,high,total))


class Head(nn.Module):
    """The country deviation is shrunk toward a shared encoder; unseen countries use zero."""
    def __init__(self, encoder, arm):
        super().__init__()
        self.arm = arm
        backbone = IAHLN(9,encoder,'ph')
        self.embed, self.position = backbone.embed, backbone.position
        self.encoder = backbone.encoder
        self.gru = encoder=='gru'
        self.deviation = nn.Embedding(len(IDS)+1,8,padding_idx=0)
        nn.init.zeros_(self.deviation.weight)
        self.head = nn.Linear(8,10)

    def context(self,d):
        x = d['x']
        encoded = self.encoder(self.embed(x)+self.position[:,-3:])
        h = (encoded[0] if self.gru else encoded)[:,-1]
        if self.arm != 'pooled':
            h = h + self.deviation(d['country'])
        a = self.head(h)
        z,u,r,raw,params = a.split(2,dim=1)
        # Smooth, observable stress: absolute previous linked U movement in pp.
        stress = t.tanh(10*(x[:,-1,2]-x[:,-2,2]).abs())
        if self.arm == 'static':
            stress = stress*0
        decay = nn.functional.softplus(raw + stress[:,None])
        offset = params[:,0].tanh() + stress
        gain = 8*(1 + .5*params[:,1].tanh())
        if self.arm == 'rational':
            # Free numerator A,B and free center/slope, expressed through
            # the algebraically identical rational-function evaluator.
            z = t.stack([t.ones_like(stress),t.zeros_like(stress)],dim=1)
            return z, t.zeros_like(z), .1*r.tanh(), t.zeros_like(z), params[:,0], gain
        return z.tanh(),u.tanh(),.1*r.tanh(),decay,offset,gain

    def forward(self,d,point=None):
        args = tuple(v[d['index']] for v in self.context(d))
        if self.arm=='linear':
            slope = args[2][:,0]*10
            if point is not None:
                return point*slope
            a,b = d['lo']*slope,d['hi']*slope
            return t.minimum(a,b),t.maximum(a,b)
        if point is not None:
            return cayley.response(point,*args)
        return cayley.envelope(d['lo'],d['hi'],*args)


def decision(d,lo,hi):
    sign = (d['lo']>TOL) | (d['hi'] < -TOL)
    safe = t.where(lo>TOL,lo,t.where(hi < -TOL,hi,0.))
    return t.where(sign & d['valid'],safe,0.)


def fit(tr,val,encoder,arm,seed,epochs=CFG['epochs']):
    t.manual_seed(seed)
    net = Head(encoder,arm)
    opt = t.optim.AdamW(net.parameters(),lr=CFG['lr'],weight_decay=.01)
    alpha = 0 if arm=='erm' else CFG['robust']
    best = float('inf')
    for epoch in range(1,epochs+1):
        net.train()
        opt.zero_grad()
        lo,hi = net(tr)
        err = tr['base'][:,2]-tr['y'][:,2]
        mse = (err+decision(tr,lo,hi)).square()
        worst = t.maximum((err+lo).square(),(err+hi).square())
        risk = ((1-alpha)*mse+alpha*worst).mean()+.01*net.deviation.weight.square().mean()
        risk.backward()
        opt.step()
        net.eval()
        with t.no_grad():
            delta = decision(val,*net(val))
            score = (val['base'][:,2]+delta-val['y'][:,2]).abs().mean().item()
            if not np.isfinite(score):
                raise ValueError('Invalid validation forecast')
            if score<best:
                best, chosen = score,epoch
                weights = {k:v.clone() for k,v in net.state_dict().items()}
    net.load_state_dict(weights)
    return net,chosen
