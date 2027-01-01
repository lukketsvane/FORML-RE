"""Shared: usable figures, groups, scores with uncertainty from resampling whole sites."""
import sys;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from core import forms,index,feats,law,tally,loglik,explained,misplaced,sampling,corr,fit1
from alpha import grow,fit_alpha,fit_aut,forks_expected
KS=range(6,13)
LAW={k:law(k,cubic=True) for k in range(4,14)}
def usable(D):
    ok=(D.share>=.8)&~D.media_type.isin(['rubbing_frottage','rti_3d'])&(D.mclass!='non_motif_artifact')&(D.mclass!='fragment_unreadable')
    if 'err' in D: ok&=D.err.isna()
    return ok
def tab(E,lo=6,hi=12,c='cub_t33',k='k_t33',w=None): return tally(E[c],E[k],lo,hi,True,w)
def boot(E,f,by,B,rng):
    """resample whole groups (sites) with replacement"""
    g=E.groupby(by).indices;K=list(g);o=[]
    for _ in range(B):
        i=np.concatenate([g[K[j]] for j in rng.integers(len(K),size=len(K))]);o.append(f(E.iloc[i]))
    return np.array(o)
def line(name,E,rng,B=0,by='sitekey'):
    O=tab(E);n=int(sum(o.sum() for o in O.values()))
    if n<30: return dict(name=name,n=n)
    a=fit_alpha(O);d=dict(name=name,n=n,alpha=a,explained=explained(O,LAW),misplaced=misplaced(O,LAW),noise=float(sampling(O,LAW,rng,60).mean()),with_alpha=explained(O,grow(a,12)))
    if B: q=boot(E[E.k_t33.between(6,12)],lambda x:fit_alpha(tab(x)),by,B,rng);d['lo'],d['hi']=np.percentile(q,[2.5,97.5])
    return d
