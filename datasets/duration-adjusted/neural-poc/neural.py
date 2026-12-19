"""Small two-head duration network. Only synthetic aggregate paths; see DESIGN.md."""
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np

HERE=Path(__file__).resolve().parent
SEEDS=(41,67,89)
T=np.arange(12,60)
ARMS=('none','generic','H','placebo')
GRID=(0.,.1,1.)


def sim(seed,n,stress=False):
    if n%2: raise ValueError("regions must come in pairs")
    r=np.random.default_rng(seed); pair=n//2
    def shared(a): return np.repeat(a,2,axis=0)
    fs=shared(r.uniform(.035,.13,pair)); phase=shared(r.uniform(0,2*np.pi,pair))
    pop=shared(r.uniform(.8,1.3,pair))
    rate=fs[:,None]*(1+.09*np.sin(np.arange(66)[None,:]*.20+phase[:,None])
                      +.035*np.cos(np.arange(66)[None,:]*.33-phase[:,None]))
    total=10000*pop[:,None]*rate
    twin=np.tile([-1.,1.],pair); base=shared(r.uniform(.85,.91,pair))+.012*twin
    dt=shared(np.arange(pair)%2); demo=shared((np.arange(pair)//2)%2)
    young=.29+.12*twin; old=.24-.08*twin; female=.5+.13*twin
    ag=np.stack([young,1-young-old,old],axis=1)
    mix=(ag[:,:,None]*np.stack([1-female,female],axis=1)[:,None,:]).reshape(n,6)
    effects=np.array([-.015,-.011,0,.004,.011,.015])
    frac=.09+.05*twin
    off=np.stack([1-frac,frac*.75,frac*.25],axis=1)
    age=np.arange(25); clocks=np.stack((age[:,None]+np.array([0,9,15]),np.broadcast_to(age[:,None],(25,3))),axis=0)
    ageweights=np.exp(-age[None,:]/(6.2+twin[:,None]*2.1));ageweights/=ageweights.sum(1,keepdims=True)
    state=(total[:,0,None,None,None]*mix[:,:,None,None]*ageweights[:,None,:,None]*off[:,None,None,:])
    features=[]; truths=[]; label=[]
    for t in range(66):
        rows=[];tl=[];bl=[]
        for c,clock in enumerate(clocks):
            near=(clock>=6)&(clock<12);long=clock>=12
            miss=np.clip(.035+.035*(clock>=12)+.025*np.sin(.4*t+phase[:,None,None]),.005,.14)
            obs=state*(1-miss[:,None])
            net=obs[:,:,near].sum(2);near_n=net.sum(1)
            long_n=obs[:,:,long].sum((1,2))
            unc=(state-obs).sum((1,2,3))
            total_t=total[:,t]
            rows.append(np.stack([rate[:,t],total_t,near_n/total_t,long_n/total_t,unc/total_t,
                                  net[:,:2].sum(1)/np.maximum(near_n,1e-12),net[:,4:].sum(1)/np.maximum(near_n,1e-12),
                                  net[:,1::2].sum(1)/np.maximum(near_n,1e-12),(near_n==0).astype(float)],axis=1))
            tl.append(state[:,:,long].sum((1,2)))
            bl.append(np.stack([long_n,long_n+unc],axis=1))
        features.append(np.stack(rows,axis=1)); truths.append(np.stack(tl,axis=1));label.append(np.stack(bl,axis=1))
        if t==65:break
        q=base[:,None,None]+.012*np.sin(.22*t+phase[:,None,None])+dt[:,None,None]*.023*np.tanh((age[None,None,:]-8)/5)+demo[:,None,None]*effects[None,:,None]
        q=np.clip(q,.821,.946)
        if stress and t>=48:q=np.minimum(.968,q+.07)
        surv=state*q[:,:,:,None]
        entry=total[:,t+1]-surv.sum((1,2,3))
        if np.any(entry<0):raise ValueError('negative entry')
        state[:,:,1:]=surv[:,:,:-1];state[:,:,-1]+=surv[:,:,-1]
        state[:,:,0]=entry[:,None,None]*mix[:,:,None]*off[:,None,:]
    return dict(features=np.stack(features,axis=1),truth=np.stack(truths,axis=1),bands=np.stack(label,axis=1))


def prepare(d,c,group):
    f=d['features'][:,:,c]; cols={'A':1,'B':5,'BD':9}[group]
    x=np.concatenate([f[:,T+k,:cols] for k in (-2,-1,0)],axis=2)
    norm=100/f[:,T,1]
    y=d['bands'][:,T+6,c]*norm[:,:,None]; truth=d['truth'][:,T+6,c]*norm
    a=100*(f[:,T,2]+f[:,T,3]); b=a+100*f[:,T,4]
    e=4.4 if c==0 else 0.
    env=np.stack([.55**2*a,.85**2*b+1.85*e],axis=2)
    return x,y,truth,env


def head(z):
    m=z[:,0];return np.stack([m-np.logaddexp(0,z[:,1]),m,m+np.logaddexp(0,z[:,2])],axis=1)


def loss(z,y,b,arm,weight):
    q=head(z); m=q[:,1]; mid=y.mean(1)
    v=np.maximum(abs(m-y[:,0]),abs(m-y[:,1]))
    dm=np.sign(m-mid); grads=[]
    for j,k in [(0,.05),(2,.95)]:
        low=(1-k)*(q[:,j]-y[:,0]); high=k*(y[:,1]-q[:,j])
        v+=np.maximum(low,high)
        g=np.where(low>=high,1-k,-k);dm+=g;grads.append(g)
    dist=m if arm=='generic' else (m-np.clip(m,b[:,0],b[:,1])) if arm in ('H','placebo') else np.zeros(len(m))
    v+=weight*dist**2;dm+=2*weight*dist
    sig=1/(1+np.exp(-np.clip(z[:,1:],-60,60)))
    return v,np.stack([dm,-grads[0]*sig[:,0],grads[1]*sig[:,1]],axis=1)


class Model:
    def __init__(self,x,y,b,seed,linear=False):
        self.mx=x.mean(0);self.sx=np.maximum(x.std(0),1e-6)
        self.my=y.mean();self.sy=max(y.mean(1).std(),.01);self.linear=linear
        self.x=(x-self.mx)/self.sx;self.y=(y-self.my)/self.sy;self.b=(b-self.my)/self.sy
        self.r=np.random.default_rng(seed);d=x.shape[1]
        self.w=([np.zeros((d,3)),np.zeros(3)] if linear else
                [self.r.normal(0,1/np.sqrt(d),(d,8)),np.zeros(8),self.r.normal(0,.2,(8,3)),np.zeros(3)])
    def fit(self,arm,weight):
        mean=[np.zeros_like(w) for w in self.w];var=[np.zeros_like(w) for w in self.w]
        for step in range(1,201):
            ids=self.r.integers(0,len(self.x),128)
            x=self.x[ids];w=self.w
            h=x if self.linear else np.tanh(x@w[0]+w[1])
            z=h@w[-2]+w[-1];_,dz=loss(z,self.y[ids],self.b[ids],arm,weight);dz/=len(x)
            grads=[h.T@dz,dz.sum(0)]
            if not self.linear:
                dh=(dz@w[-2].T)*(1-h*h);grads=[x.T@dh,dh.sum(0),*grads]
            for j,g in enumerate(grads):
                mean[j]=.9*mean[j]+.1*g;var[j]=.999*var[j]+.001*g*g
                w[j]-=.012*(mean[j]/(1-.9**step))/(np.sqrt(var[j]/(1-.999**step))+1e-8)
        return self
    def predict(self,x):
        z=(x-self.mx)/self.sx
        h=z if self.linear else np.tanh(z@self.w[0]+self.w[1])
        return np.maximum(0.,head(h@self.w[-2]+self.w[-1])*self.sy+self.my)
    def fingerprint(self):
        return hashlib.sha256(b''.join(a.tobytes() for a in [*self.w,self.mx,self.sx,np.array([self.my,self.sy])])).hexdigest()


def worst(p,y):
    return p[:,2]-p[:,0]+20*np.maximum.reduce([p[:,0]-y[:,0],y[:,1]-p[:,2],np.zeros(len(y))])


def flat(x):return x.reshape(-1,x.shape[-1])


def references(d,c):
    f=d['features'][:,T,c]
    near,long,unknown=(100*f[:,:,j] for j in (2,3,4))
    a=near+long;b=a+unknown;e=4.4 if c==0 else 0.
    center=.70**2*(a+b)/2+(1+.70)*e/2
    acc=b+2*e
    return {k:np.stack(vals,axis=2) for k,vals in {
        'persistence':(long,long+unknown/2,long+unknown),
        'accounting':(0*acc,acc/2,acc),
        'survival':(center,center,center)}.items()}


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    train,dev,cal=[sim(s,n) for s,n in [(735101,240),(735103,80),(735107,100)]]
    idx=np.random.default_rng(4159)
    region=np.arange(0,100,2)+idx.integers(0,2,50);origin=idx.integers(0,48,50)
    bank={};settings={}
    def ens(nets,x):return np.mean([m.predict(x) for m in nets],axis=0)
    for c,clock in enumerate(('search','minimum')):
        for group in ('A','B','BD'):
            x,y,_,b=prepare(train,c,group);xd,yd,_,_=prepare(dev,c,group);xc,yc,_,_=prepare(cal,c,group)
            for size in ((24,) if group!='B' else (12,24,48)):
                subset=lambda a:flat(a[:,-size:])
                sx,sy,sb=map(subset,(x,y,b))
                placebo=np.roll(b,len(b)//2,axis=0).copy();ctr=placebo.mean(2)-b.mean(2)
                placebo=subset(b+ctr[:,:,None])
                zero=[Model(sx,sy,sb,seed).fit('none',0) for seed in SEEDS]
                for arm in (('none',) if group=='A' else ('none','generic','H','placebo','linear')):
                    trials=[]
                    for lam in (GRID if arm in ('generic','H','placebo') else (0.,)):
                        if arm=='linear': nets=[Model(sx,sy,sb,seed,True).fit('none',0) for seed in SEEDS]
                        elif lam==0:nets=zero
                        else:nets=[Model(sx,sy,placebo if arm=='placebo' else sb,seed).fit(arm,lam) for seed in SEEDS]
                        val=worst(ens(nets,flat(xd)),flat(yd)).mean()
                        trials.append((val,lam,nets))
                    _,lam,nets=min(trials,key=lambda a:(a[0],a[1]))
                    pred=ens(nets,xc[region,origin]);target=yc[region,origin]
                    q=np.sort(np.maximum(pred[:,0]-target[:,0],target[:,1]-pred[:,2]))[45]
                    key=(c,group,size,arm);bank[key]=(nets,q)
                    settings[str(key)]=dict(weight=lam,offset=float(q),weights_sha256=[m.fingerprint() for m in nets])
    ref_offset={}
    for c in (0,1):
        _,cy,_,_=prepare(cal,c,'B');target=cy[region,origin]
        for name,ps in references(cal,c).items():
            p=ps[region,origin]
            q=float(np.sort(np.maximum(p[:,0]-target[:,0],target[:,1]-p[:,2]))[45])
            ref_offset[c,name]=q;settings[str((c,'B',24,name))]=dict(weight=0.,offset=q)
    (out/'fit-lock.json').write_text(json.dumps(dict(settings=settings,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),HERE/'DESIGN.md')}),indent=1)+'\n')
    data={s:sim(735109,200,s=='shock') for s in ('normal','shock')}
    # Compact binary arrays: each key holds regional trajectories, not iid rows.
    pp={};ys={}
    for s,d in data.items():
        for (c,group,size,arm),(nets,q) in bank.items():
            x,_,truth,b=prepare(d,c,group)
            p=ens(nets,flat(x)).reshape(200,48,3)
            p[:,:,0]=np.maximum(0,np.minimum(p[:,:,0]-q,p[:,:,1]));p[:,:,2]=np.maximum(p[:,:,2]+q,p[:,:,1])
            pp[f'{s}-{c}-{group}-{size}-{arm}']=p
            ys[f'{s}-{c}']=truth
        for c in (0,1):
            for name,p in references(d,c).items():
                q=ref_offset[c,name]
                p[:,:,0]=np.maximum(0,np.minimum(p[:,:,0]-q,p[:,:,1]))
                p[:,:,2]=np.maximum(p[:,:,2]+q,p[:,:,1])
                pp[f'{s}-{c}-B-24-{name}']=p
    np.savez_compressed(out/'forecasts.npz',**pp)
    (out/'prediction-lock.json').write_text(json.dumps({p:hashlib.sha256((out/p).read_bytes()).hexdigest() for p in ('fit-lock.json','forecasts.npz')})+'\n')
    np.savez_compressed(out/'truth.npz',**ys)
    scores={};family_scores={}
    for key,p in pp.items():
        s,c,group,size,arm=key.split('-');truth=ys[f'{s}-{c}']
        _,_,_,b=prepare(data[s],int(c),group)
        l,m,h=p[:,:,0],p[:,:,1],p[:,:,2]
        si=h-l+20*np.maximum.reduce([l-truth,truth-h,np.zeros_like(truth)])
        family_scores[key]=si.reshape(100,2,48).mean((1,2))
        scores[key]=dict(coverage=((l<=truth)&(truth<=h)).mean(),width=(h-l).mean(),score=si.mean(),
                         mae=np.abs(m-truth).mean(),outside=((m<b[:,:,0])|(m>b[:,:,1])).mean(),
                         weight=settings[str((int(c),group,int(size),arm))]['weight'])
    with (out/'summary.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['run',*next(iter(scores.values()))]);w.writeheader()
        for k,v in scores.items():w.writerow(dict(run=k,**v))
    tag='normal-0-B-24-';r=scores[tag+'H'];rng=np.random.default_rng(735127);res=rng.integers(0,100,(2000,100))
    diff={}
    for k in ('none','generic','placebo'):
        ds=family_scores[tag+'H']-family_scores[tag+k]
        diff[k]=[ds.mean(),*np.quantile(ds[res].mean(1),[.025,.975])]
    active=r['weight']>0 and r['outside']>0
    win=active and all(diff[a][2]<0 and r['coverage']>=scores[tag+a]['coverage']-.03 for a in ('none','generic')) and r['coverage']>=.85 and r['mae']<=1.05*scores[tag+'none']['mae']
    result=dict(primary_pass=bool(win),active=bool(active),primary=r,contrasts=diff)
    (out/'verdict.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);run(p.parse_args().output)
