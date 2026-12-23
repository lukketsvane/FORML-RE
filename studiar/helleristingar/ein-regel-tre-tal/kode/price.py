"""Fit P(T|k) ~ prod m_j^(x_j(T)) for forms that are not rows; resample whole places."""
import sys;sys.path.insert(0,'work')
import numpy as np,pandas as pd,pickle
from mlib import *
T={k:table(k) for k in range(4,17)}
def design(k,cols,rows=False):
    R=T[k];X=np.array([[r[c] if not callable(c) else c(r) for c in cols] for r in R],float);keep=np.array([rows or not r['row'] for r in R]);return X,keep
class Fit:
    def __init__(s,cols,ks=range(8,13),rows=False):
        s.cols=cols;s.ks=list(ks);s.X={};s.keep={}
        for k in s.ks: s.X[k],s.keep[k]=design(k,cols,rows)
    def stats(s,E,by=None):
        """n_k and sums of x, per place"""
        E=E[E.k_t33.isin(s.ks)];kp=np.array([s.keep[k][i] for k,i in zip(E.k_t33,E.ix)],bool);E=E[kp]
        X=np.array([s.X[k][i] for k,i in zip(E.k_t33,E.ix)]).reshape(len(E),len(s.cols));K=np.stack([(E.k_t33==k).values for k in s.ks],1).astype(float)
        g=pd.factorize(E[by] if by else np.arange(len(E)))[0];G=g.max()+1 if len(g) else 0;N=np.zeros((G,len(s.ks)));S=np.zeros((G,len(s.cols)));np.add.at(N,g,K);np.add.at(S,g,X);return N,S
    def solve(s,n,S,th0=None):
        th=np.full(len(s.cols),np.log(.5)) if th0 is None else th0.copy()
        for it in range(60):
            g=S.copy();H=np.zeros((len(th),len(th)))
            for j,k in enumerate(s.ks):
                if n[j]<=0: continue
                X=s.X[k][s.keep[k]];l=X@th;l-=l.max();p=np.exp(l);p/=p.sum();mu=p@X;g-=n[j]*mu;H+=n[j]*((X*p[:,None]).T@X-np.outer(mu,mu))
            H+=1e-9*np.eye(len(th));d=np.linalg.solve(H,g);d=np.clip(d,-1,1);th+=d
            if abs(d).max()<1e-9: break
            if abs(th).max()>12: break
        return th
    def loglik(s,E,th):
        E=E[E.k_t33.isin(s.ks)];o=0
        for k in s.ks:
            i=E.ix[E.k_t33==k].values;i=i[s.keep[k][i]];X=s.X[k];l=X@th;l=l-np.log(np.exp(l[s.keep[k]]).sum());o+=l[i].sum()
        return o
    def run(s,E,by='place',B=1000,rng=None):
        N,S=s.stats(E,by);th=s.solve(N.sum(0),S.sum(0));out=[]
        rng=rng or np.random.default_rng(3);G=len(N)
        for _ in range(B):
            w=np.bincount(rng.integers(G,size=G),minlength=G).astype(float);out.append(s.solve(w@N,w@S,th))
        q=np.exp(np.percentile(out,[2.5,97.5],axis=0)) if B else None
        return dict(m=np.exp(th),lo=q[0] if B else None,hi=q[1] if B else None,n=int(N.sum()),places=G,boot=np.array(out))
