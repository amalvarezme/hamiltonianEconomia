"""Coherent anchor, origin-only information, matched additive corrections and storage."""
import csv
from copy import deepcopy
import json
from pathlib import Path
import sys

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'peer-context-pilot'))
import context_model as cm
import design
import panel
import controls
import networks
import pilot

CFG = json.loads((ROOT/'settings.json').read_text())
COLS = CFG['features']
GROUPS = ['intercept','rate_history','quarter','country','anchor_move','availability',*COLS]


def close(raw,u):
    """Euclidean projection of P,E holding unemployment fixed at u (rates in percent)."""
    a = 1-u/100
    p = np.clip((raw[:,0]+a*raw[:,1])/(1+a*a),0,100)
    return np.stack([p,a*p,u],axis=1)


def protect(raw,base):
    radius = CFG['radius_pp']
    return close(raw, np.clip(raw[:,2],base-radius,base+radius))


def anchors(data,keys,h):
    all_u = []
    joint = []
    for c,t in keys:
        history,starts = panel.history(data[c],t-h)
        obs = controls.predict(history,h,starts=starts)
        all_u.append(obs)
        if h==1:
            # Same conditional estimator as B2 for the other two permutations.
            pe = [np.clip(controls._regression_forecast([x[:,order] for x in history],h),0,100)
                  for order in ([1,2,0],[0,2,1])]
        else:
            pe = [np.clip(controls._seasonal_change([x[:,order] for x in history],h,starts),0,100)
                  for order in ([1,2,0],[0,2,1])]
        joint.append([*pe,obs['B2' if h==1 else 'B3']])
    return np.asarray(joint),{k:np.array([a[k] for a in all_u]) for k in all_u[0]}


def prepare(h):
    data = panel.read()
    table = design.read_context(data)
    ctx = {k:[r[name] for name in COLS] for k,r in table.items()}
    parts = []
    for keys in panel.windows(data,h):
        x,y,w = panel.arrays(data,keys,h)
        raw, control = anchors(data,keys,h)
        b = close(raw,raw[:,2])
        features = cm.encode(data,keys,h,ctx,COLS).astype(float)
        # Common width accommodates the five availability indicators over eight quarters.
        z = np.zeros((len(x),len(GROUPS),40))
        z[:,0,0] = 1
        z[:,1,:24] = np.clip((x-b[:,None,:]).reshape(len(x),24)/5,-3,3)
        z[:,2,:4] = features[:,0,:4]
        z[:,3,:19] = features[:,0,4:cm.OFFSET]
        z[:,4,:3] = np.clip((b-x[:,-1])/5,-3,3)
        z[:,5,:] = features[:,:,cm.OFFSET+len(COLS):].reshape(len(x),40)
        z[:,6:,:8] = features[:,:,cm.OFFSET:cm.OFFSET+len(COLS)].transpose(0,2,1)
        parts.append(dict(keys=keys,x=z,b=b,raw=raw,controls=control,y=y,w=w))
    # Recheck references against the immutable first release at every test origin.
    released = {}
    with (cm.PREVIOUS/'Results/forecasts.csv').open() as f:
        for r in csv.DictReader(f):
            if r['model']=='control' and int(r['h'])==h:
                released[r['arm'],r['country'],r['target']]=float(r['u_hat'])
    for tag,values in parts[-1]['controls'].items():
        expected=[released[tag,c,panel.quarter(t)] for c,t in parts[-1]['keys']]
        np.testing.assert_allclose(values,expected,rtol=0,atol=1e-10)
    return parts


def inputs(d,arm):
    z=torch.as_tensor(d['x'],dtype=torch.float64).clone()
    if arm=='masks':
        z[:,6:]=0
    if arm!='vacancy':
        z[:,-1]=0
    if arm not in ('vacancy','vacancy_mask'):
        z[:,5,len(COLS)-1::len(COLS)]=0
    return z,torch.as_tensor(d['b'],dtype=torch.float64)


def stocks(y):
    p,e,u = y.unbind(1)
    return torch.stack([e,p-e,100-p],1)


def storage(y,b,arm):
    """One-step storage on the coherent simplex, not inferred from free forecasts."""
    v=stocks(b)
    scale=torch.ones_like(v)
    if arm in ('energy','permuted'):
        scale=1/v.clamp_min(1.)
        scale=scale/scale.mean(1,keepdim=True)
        if arm=='permuted':
            scale=scale.roll(1,1)
    return .5*(scale*(stocks(y)-v).square()).sum(1)


class Additive(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.ModuleList(nn.Sequential(nn.Linear(40,CFG['hidden'],bias=False),
                        nn.Tanh(),nn.Linear(CFG['hidden'],3,bias=False)) for _ in GROUPS)
        for layer in self.layers:
            nn.init.normal_(layer[-1].weight,std=.01)

    def forward(self,z,b,arm):
        terms=torch.stack([layer(z[:,j]) for j,layer in enumerate(self.layers)],1)
        raw=b+terms.sum(1)
        u=raw[:,2].clamp(0,100)
        if arm in ('free','soft'):
            return raw.clamp(0,100),terms
        a=1-u/100
        p=((raw[:,0]+a*raw[:,1])/(1+a.square())).clamp(0,100)
        return torch.stack([p,a*p,u],1),terms


def fit(train,val,test,seed,arm,epochs):
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model=Additive().double()
    optimizer=torch.optim.AdamW(model.parameters(),lr=CFG['lr'],weight_decay=CFG['decay'])
    z,b=inputs(train,arm)
    y,w=map(torch.as_tensor,(train['y'],train['w']))
    vz,vb=inputs(val,arm)
    vy,vw=map(torch.as_tensor,(val['y'],val['w']))
    log,best=[],float('inf')
    for epoch in range(1,epochs+1):
        optimizer.zero_grad()
        pred,_=model(z,b,arm)
        loss=(pred-y).square().mean(1)
        if arm=='soft':
            p,e,u=pred.unbind(1)
            loss=loss+pilot.CFG['penalty']*(e-p*(1-u/100)).square()
        if arm in ('energy','isotropic','permuted'):
            loss=loss+CFG['storage_strength']*storage(pred,b,arm)
        objective=w@loss
        objective.backward()
        optimizer.step()
        with torch.no_grad():
            estimate,_=model(vz,vb,arm)
            value=(vw@(estimate-vy).square().mean(1)).item()
        if not np.isfinite([value,objective.item()]).all():
            raise ValueError('Nonfinite objective')
        log.append(dict(epoch=epoch,loss=objective.item(),val_loss=value,selected=False))
        if value<best:
            best,which,state=value,epoch,deepcopy(model.state_dict())
    log[which-1]['selected']=True
    model.load_state_dict(state)
    with torch.no_grad():
        out,terms=model(*inputs(test,arm),arm)
    return out.numpy(),terms.numpy(),log


def explain(b,terms,radius):
    """Straight-line integrated contributions to the clipped U residual, in pp."""
    pieces=terms[:,:,2]
    delta=pieces.sum(1)
    lower=np.maximum(-radius,-b[:,2])
    upper=np.minimum(radius,100-b[:,2])
    realized=np.clip(delta,lower,upper)
    factor=np.divide(realized,delta,out=np.ones_like(delta),where=delta!=0)
    return pieces*factor[:,None]
