"""How much of the form of a figure is shared with others of the same place, subject or source? Variance and information, both against shuffled labels."""
import sys;sys.path.insert(0,'work')
from base import *
def info(lab,grp,rng,B=20,strata=None):
    """mutual information in bits between form label and group, minus its mean under shuffling (within strata)"""
    a=pd.factorize(lab)[0];g=pd.factorize(grp)[0];n=len(a);G=g.max()+1
    def mi(g):
        c=np.unique(a.astype(np.int64)*G+g,return_counts=True)[1]/n;pa=np.bincount(a)/n;pg=np.bincount(g,minlength=G)/n;h=lambda p:-(p[p>0]*np.log2(p[p>0])).sum();return h(pa)+h(pg)-h(c)
    s=np.zeros(n,int) if strata is None else pd.factorize(strata)[0];o=np.argsort(s,kind='stable');cut=np.flatnonzero(np.diff(s[o]))+1;blocks=np.split(o,cut);null=[]
    for _ in range(B):
        q=g.copy()
        for b in blocks: q[b]=g[rng.permutation(b)]
        null.append(mi(q))
    p=np.bincount(a)/n;H=-(p[p>0]*np.log2(p[p>0])).sum();return mi(g)-np.mean(null),np.std(null),H
def share(v,grp):
    """share of the variance of v that lies between groups (one-way random effects, unequal sizes)"""
    d=pd.DataFrame(dict(v=np.asarray(v,float),g=np.asarray(grp)));s=d.groupby('g').v.agg(['mean','size','var']);s=s[s['size']>1];N=s['size'].sum();G=len(s);m=(s['mean']*s['size']).sum()/N;msb=(s['size']*(s['mean']-m)**2).sum()/(G-1);msw=(s['var']*(s['size']-1)).sum()/(N-G);n0=(N-(s['size']**2).sum()/N)/(G-1);b=max(0.,(msb-msw)/n0);return b/(b+msw)
