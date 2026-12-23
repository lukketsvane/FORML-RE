"""Twelve figures with seven limbs, cut by hand from their forms: eleven are rows and one has three pairs."""
import sys;sys.path.insert(0,'work')
from draw import *
import cut
from base import forms
from trees import parse
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
F={pairs(c):c for c in forms(7,True)};ODD=3006;S=[2052,2065,2043,2012,2000,2063,2039,2054,ODD,2069,2023,2051];assert sum(s//1000==3 for s in S)==1 and len(set(S))==12
W,CW,RH=141,23.5,24.4;H=2*RH-2;fig=page(W,H);ax=canvas(fig)
for i,s in enumerate(S):
    p=s//1000;g=np.random.default_rng(cut.seed(F[p],s));kw=dict(bend=float(g.uniform(.35,.75)),jit=float(g.uniform(.15,.42)),spread=float(g.uniform(1.0,1.45)),w=(.026,.05),lim=(.32,2.1));cut.cut(ax,F[p],(i%6+.5)*CW,H-(i//6+.5)*RH+1,21.2,s=s,rough=1.25,tries=1500,**kw)
fig.savefig('work/figs/twelve.pdf');fig.savefig('work/figs/twelve.png',dpi=170);print('the odd one is number',S.index(ODD)+1,F)
