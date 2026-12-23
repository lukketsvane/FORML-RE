"""Prediction Y fell. What strings the wings of a plan otherwise than the count? Among plans with the same joints: how far the stringing lies from the count, how far it lies from the count once a mirror is given one weight, and what luck alone gives. usage: house_string.py"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import pandas as pd,numpy as np
from collections import defaultdict
from strung2 import S0,PR,KEY,cn
def load(q):
    X=defaultdict(lambda:None)
    for k,c in zip(q.k_t33,q['c1.0']):
        z=KEY.get((int(k),cn(c)))
        if z and z[0] in PR:
            if X[z[0]] is None: X[z[0]]=np.zeros(len(PR[z[0]]))
            X[z[0]][z[1]]+=1
    return X
def G(X,w):
    g=0
    for s,o in X.items():
        m=np.array([x[0] for x in S0[s]],float);p=np.asarray(PR[s])*w**(m-m.min());p=p/p.sum();e=o.sum()*p;k=o>0;g+=2*(o[k]*np.log(o[k]/e[k])).sum()
    return g
def luck(X,w,B=2000,seed=1):
    r=np.random.default_rng(seed);out=np.zeros(B)
    for s,o in X.items():
        m=np.array([x[0] for x in S0[s]],float);p=np.asarray(PR[s])*w**(m-m.min());p=p/p.sum();y=r.multinomial(int(o.sum()),p,size=B).astype(float);e=o.sum()*p;out+=2*np.where(y>0,y*np.log(np.where(y>0,y,1)/e),0).sum(1)
    return out
a=pd.read_parquet('city/twins_sealed.parquet');b=pd.read_parquet('city/twins_seen.parquet');Wg=np.exp(np.arange(-2,3.01,.02))
for n,q in (('sealed',a),('sealed, once',a[~a.twin]),('seen, once',b[~b.twin]),('all, once',pd.concat([a[~a.twin],b[~b.twin]]))):
    X=load(q);g0=G(X,1.);l0=luck(X,1.);gs=np.array([G(X,w) for w in Wg]);w=Wg[gs.argmin()];g1=gs.min();l1=luck(X,w);ok=Wg[gs-g1<3.84]
    print(f"{n:14s} plans {int(sum(o.sum() for o in X.values()))} | from the count G {g0:.1f} luck {l0.mean():.1f} p {(l0>=g0).mean():.4f} | a mirror counts {w:.2f} times what the count gives it ({ok.min():.2f} to {ok.max():.2f}), then G {g1:.1f} luck {l1.mean():.1f} p {(l1>=g1).mean():.3f} | gain {g0-g1:.1f}, part of what is above luck {(g0-g1-1)/(g0-l0.mean()):.2f}")
