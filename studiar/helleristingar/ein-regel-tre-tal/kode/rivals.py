"""Rival rules for the same counts: no number (counting, twin-tips, comb, all equal) and one number (where = alpha, sharpened count = a, depth of split = beta)."""
import sys;sys.path.insert(0,'work')
from base import *;from core import loglik
from scipy.optimize import minimize_scalar
from math import lgamma
from trees import parse
def splits(code):
    """sizes on the two sides of every inner stretch of a cubic tree, and the counts around every joint"""
    A=parse(code);S={}
    def n(u,p):
        if len(A[u])==1: return 1
        if (u,p) not in S: S[(u,p)]=sum(n(v,u) for v in A[u] if v!=p)
        return S[(u,p)]
    return [tuple(sorted(n(v,u) for v in A[u])) for u in A if len(A[u])==3]
def beta(k,b):
    """Aldous-type weights on joints: product over joints of a function of the three counts around it, relative to the counting law"""
    w=np.array([np.exp(sum(b*np.log(max(s)/k) for s in splits(c))) for c in forms(k,True)]);p=LAW[k]*w;return p/p.sum()
def fam(O,name):
    if name=='alpha': a=fit_alpha(O);return a,grow(a,12)
    if name=='a': a=fit_aut(O);return a,{k:LAW[k]**a/(LAW[k]**a).sum() for k in O}
    f=lambda b:-sum((O[k]*np.log(beta(k,b))).sum() for k in O);r=minimize_scalar(f,bounds=(-6,6),method='bounded');return r.x,{k:beta(k,r.x) for k in O}
if __name__=='__main__':
    rng=np.random.default_rng(5);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.half==0)];O=tab(E)
    for n,P in (('counting law',LAW),('all forms equal',{k:np.ones(len(LAW[k]))/len(LAW[k]) for k in O}),('limbs only on limb tips (Yule)',grow(0.,12)),('no limb on a limb (comb)',grow(.999,12))): print(f'{n:34s} explained {explained(O,P):7.3f} misplaced {misplaced(O,P):.3f}')
    for n in ('alpha','a','beta'): v,P=fam(O,n);print(f'{n:34s} explained {explained(O,P):7.3f} misplaced {misplaced(O,P):.3f} value {v:.3f}')
    for f in ('animal','human','vessel','symbol','scene_or_unclassified'):
        o=tab(E[E.family==f]);print(f,{n:(round(fam(o,n)[0],3),round(explained(o,fam(o,n)[1]),3)) for n in ('alpha','a','beta')})
    A=grow(fit_alpha(O),12);print('share with one axis',{k:(round(float(E[E.k_t33==k].axes_t33.eq(1).mean()),3),round(float(LAW[k][[i for i,c in enumerate(forms(k,True)) if feats(c)[0]==1]].sum()),3) if False else None) for k in range(6,13)})
