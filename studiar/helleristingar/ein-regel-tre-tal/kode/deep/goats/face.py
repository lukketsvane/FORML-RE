"""which way does it look: legs are the limbs that hang side by side; the head is the end where the horns, or the longest limb on the other side, stand"""
import numpy as np
def start(X,n=.4):
    X=X[:,:2];s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];j=max(1,min(len(X)-1,np.searchsorted(s,n*s[-1])));v=X[j]-X[0];return v/max(np.hypot(*v),1e-9)
def read(q):
    """q: list of (pos,base,p,w,X). returns dict: down (unit), legs (index), horn (index), side (+1 looks right when the legs are down), margin"""
    if len(q)<4: return None
    B=np.array([l[4][0,:2] for l in q],float);T=np.array([l[4][-1,:2] for l in q],float);p=np.array([l[2] for l in q]);U=np.array([start(l[4]) for l in q]);V=T-B;V/=np.maximum(np.hypot(*V.T),1e-9)[:,None];M=.5*(U+V);M/=np.maximum(np.hypot(*M.T),1e-9)[:,None]
    best=None
    for t in np.arange(0,2*np.pi,np.pi/36):
        d=np.array([np.cos(t),np.sin(t)]);a=np.array([-d[1],d[0]])*-1   # a: to the right when d is down (y down)
        c=M@d;g=c>.77
        if g.sum()<2: continue
        s=B[g]@a;sp=np.ptp(s);r=(c[g]**4*np.minimum(p[g],.35)/.35).sum()*.5+min(sp,.8)*3+min(g.sum(),4)*.25-.5*(p[g].std()/p[g].mean())
        r+=.25*d[1]          # a slight wish for legs that hang down on the page
        if best is None or r>best[0]: best=(r,d,a,g)
    if best is None: return None
    r,d,a,g=best;s=B@a;mid=.5*(s[g].min()+s[g].max());sp=max(np.ptp(s[g]),.05);o=~g&((U@d)<.45)
    if not o.any(): return dict(down=d,right=a,legs=np.where(g)[0],horn=None,side=0,margin=0,score=r)
    i=np.where(o)[0];h=i[np.argmax(p[i])];m=(s[h]-mid)/sp
    return dict(down=d,right=a,legs=np.where(g)[0],horn=int(h),side=int(np.sign(m)),margin=float(abs(m)),len=float(p[h]),score=r)
