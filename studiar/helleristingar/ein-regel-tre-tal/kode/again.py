"""The rule with a memory. With chance m the new limb goes beside the last one (either side of its joint); otherwise every stretch is equally likely. Exact: a figure with its last limb marked is a tree hung up by that limb."""
import sys;sys.path.insert(0,'work')
import numpy as np
from functools import lru_cache
from core import forms,index
from form import canon
def mk(a,b): return (a,b) if a<=b else (b,a)     # hung tree: () is a tip, (left,right) a joint; sorted
def code(t):
    """form of the whole figure, given it hangs by the marked tip"""
    A={0:[1],1:[0]};n=[2]
    def go(u,t):
        for c in t: v=n[0];n[0]+=1;A[u].append(v);A[v]=[u];go(v,c)
    go(1,t);return canon(A)
code=lru_cache(None)(code)
@lru_cache(None)
def moves(t):
    """t hangs by the last limb. Returns (beside the last limb: two hung trees), (every stretch: hung trees), hung by the new limb."""
    out=[]
    def walk(s,up):
        # up: the rest of the figure seen from the top of s's stretch, as a hung tree; new limb in the middle of the stretch above s
        out.append(mk(s,up))
        if s:
            a,b=s;walk(a,mk(b,up));walk(b,mk(a,up))
    walk(t,())          # the last limb itself: stretch between the marked tip and its joint
    if not t: return (),tuple(out)
    a,b=t;return (mk(a,mk(b,())),mk(b,mk(a,()))),tuple(out)
def shares(hi,m):
    """share of every form for k=4..hi"""
    S={((),()):1.};O={}           # k=3
    for k in range(4,hi+1):
        T={}
        for t,p in S.items():
            near,all_=moves(t)
            for q in near: T[q]=T.get(q,0)+p*m/2
            for q in all_: T[q]=T.get(q,0)+p*(1-m)/len(all_)
        S=T;ix=index(k,True);v=np.zeros(len(ix))
        for t,p in S.items(): v[ix[code(t)]]+=p
        O[k]=v
    return O
if __name__=='__main__':
    from base import *;from core import fit1
    Z=shares(12,0.);print('m=0 is the counting law',max(abs(Z[k]-LAW[k]).max() for k in range(4,13)),'stretches at k=6',len(moves(((),((),((),()))))[1]) )
    fm=lambda O:fit1(lambda m:loglik(O,shares(12,m)),0.,.98,n=26)
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup]
    for h in (0,1):
        for n,e in [('all',E[E.half==h])]+[(f,E[(E.half==h)&(E.family==f)]) for f in ('human','animal','vessel','symbol','scene_or_unclassified')]:
            O=tab(e);m=fm(O);a=fit_alpha(O);print(h,f'{n:24s} m {m:.3f} explained {explained(O,shares(12,m)):.3f} | alpha {a:.3f} explained {explained(O,grow(a,12)):.3f} | law {explained(O,LAW):.3f}')
