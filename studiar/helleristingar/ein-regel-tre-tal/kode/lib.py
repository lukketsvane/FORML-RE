"""Own tools: the law with a weight on new pairs, exact on the forms; fit; bootstrap over places."""
import sys
sys.path.insert(0,'work')
import numpy as np,pandas as pd,pickle
from math import factorial
from core import forms
from trees import parse,moves
def npairs(code):
    A=parse(code);return sum(1 for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2)
KS=list(range(5,13))
CODE={k:list(forms(k,True)) for k in range(4,13)};IX={k:{c:i for i,c in enumerate(CODE[k])} for k in CODE};PAIR={k:np.array([npairs(c) for c in CODE[k]]) for k in CODE}
MV={k:[[(IX[k+1][t],PAIR[k+1][IX[k+1][t]]-PAIR[k][i]) for a,_,t in moves(c) if a=='edge'] for i,c in enumerate(CODE[k])] for k in range(4,12)}
def grow(w,top=12):
    P={4:np.ones(1)}
    for k in range(4,top):
        q=np.zeros(len(CODE[k+1]))
        for i,p in enumerate(P[k]):
            g=np.array([w if d>0 else 1. for _,d in MV[k][i]]);g/=g.sum()
            for (t,_),x in zip(MV[k][i],g): q[t]+=p*x
        P[k+1]=q
    return P
L2=np.arange(-9,9.001,.05);W=2.**L2
K=range(6,13);OFF={};n0=0
for k in K: OFF[k]=n0;n0+=len(CODE[k])
PW=np.stack([np.concatenate([g[k] for k in K]) for g in (grow(w) for w in W)]);LP=np.log(np.maximum(PW,1e-300));ONE=int(np.argmin(np.abs(W-1)))
def idx(k,c): return np.array([OFF[int(a)]+IX[int(a)][b] for a,b in zip(k,c)],int)
def fit(i,wt=None):
    """i: positions of figures; ML of w on a fine grid"""
    x=np.bincount(i,weights=wt,minlength=n0);return W[int(np.argmax(LP@x))]
def ci(i,g,B=400,seed=1,wt=None):
    rng=np.random.default_rng(seed);u,h=np.unique(np.asarray(g),return_inverse=True);X=np.zeros((len(u),n0));np.add.at(X,(h,i),1. if wt is None else wt);b=[W[int(np.argmax(LP@X[rng.integers(len(u),size=len(u))].sum(0)))] for _ in range(B)];return tuple(np.percentile(b,[2.5,97.5]))
def rock():
    from base import usable
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E['clear']=E['c1.0']==E.cub_t33;E['strict']=E['c1.5']==E.cub_t33;return E
if __name__=='__main__':
    print({k:len(CODE[k]) for k in CODE},[ (k,dict(zip(*np.unique(PAIR[k],return_counts=True)))) for k in K])
    from core import law
    g=grow(1.);print('count recovered at w=1, largest error',max(np.abs(g[k]-law(k,cubic=True)).max() for k in K))
    for w in (1/9,1/3,.5,1,1.75,3,8): print(round(w,3),'three pairs with six limbs, one in',round(1/grow(w)[6][PAIR[6]==3][0],1))
