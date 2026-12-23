"""Figures thrown by the rule: the history first, every stretch with the same chance; then a drawing that fits it, in the rough hand. Weights w other than one count a lone limb as w places."""
import sys;sys.path.insert(0,'work')
from grow import *
from form import canon
def lone(s):
    """which stretches end in a limb that is not yet in a pair"""
    A=s.tree();tip=lambda u:len(A[u])==1;o=[]
    for _,u,v in s.E:
        t,q=(u,v) if tip(u) else (v,u) if tip(v) else (None,None);o.append(t is not None and not any(tip(x) for x in A[q] if x!=t))
    return np.array(o)
def pick(s,r,w=1.): p=np.where(lone(s),w,1.) if len(s.T)>3 else np.ones(len(s.E));return int(r.choice(len(p),p=p/p.sum()))
def throw(k,sd,w=1.,B=.062,start=None,keep=False,**kw):
    """grown to k limbs. The stretch is drawn by lot once and kept, however hard it is to draw there"""
    for t in range(60):
        r=np.random.default_rng([97,sd]);R=np.random.default_rng([98,sd,t]);g=start.copy() if start else Grow(R,B=B);g.r=R;S=[g.copy()];ok=True
        while len(g.T)<k:
            n=len(g.T);l=.46*n**-.2;h=np.random.default_rng([97,sd,n]);j=pick(g,h,w)      # the lot does not depend on the drawing
            if not any(g.any(j,L=(.6*l*z,1.15*l*z),gap=q,tries=160,**kw) for z,q in ((1,1.7),(.8,1.5),(.6,1.3),(.5,1.15))): ok=False;break
            S.append(g.copy())
        if ok: return S if keep else g
    return None
def code(g): return canon(g.tree())
if __name__=='__main__':
    from base import forms,LAW
    import collections
    for k in (6,8):
        c=collections.Counter();f=0
        for sd in range(150):
            g=throw(k,sd)
            if g is None: f+=1
            else: c[code(g)]+=1
        print(k,'not drawn',f,[c[x] for x in forms(k,True)],'the count',np.round(150*LAW[k],1))
