"""Medial-axis tree of a figure. A limb counts when it sticks out at least tau (share of figure length) and at least kappa times its own breadth where it leaves the body."""
import numpy as np,cv2,heapq
from skimage.morphology import skeletonize
from skel import _trace
EL=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def fillholes(m,small=None):
    n,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4);bg=l[0,0];o=m.copy();h=0;box=m.any(0).sum()*m.any(1).sum()
    for k in range(1,n):
        if k==bg: continue
        if s[k,4]>=.0015*box: h+=1
        if small is None or s[k,4]<small*box: o[l==k]=1
    return o,h
def body(im,close=2,seal=0,pad=12):
    """Main part as a solid silhouette. close, seal in px. seal: also shut wider gaps in an outline when that encloses a large area."""
    m=np.pad(im,pad)
    if close: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,EL(close))
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    a=s[1:,4];tot=a.sum();share=a.max()/tot;parts=int((a>=.02*tot).sum());m=(l==a.argmax()+1).astype(np.uint8);ink=int(m.sum())
    f,h=fillholes(m);sealed=False
    if seal:
        c=cv2.morphologyEx(m,cv2.MORPH_CLOSE,EL(seal));g,_=fillholes(c);new=((g==1)&(f==0)&(c==0)).astype(np.uint8)
        n2,l2,s2,_=cv2.connectedComponentsWithStats(new,connectivity=4)
        big=[k for k in range(1,n2) if s2[k,4]>.6*ink]
        if big:
            add=np.isin(l2,big).astype(np.uint8);f=cv2.morphologyEx(np.maximum(f,cv2.dilate(add,EL(1))),cv2.MORPH_CLOSE,EL(seal));f=np.maximum(f,m);f,_=fillholes(f)
            n3,l3,s3,_=cv2.connectedComponentsWithStats(f,connectivity=8);f=(l3==s3[1:,4].argmax()+1).astype(np.uint8);sealed=True
    return f,m,share,parts,h,sealed
class Tree:
    def __init__(s,m):
        r=cv2.distanceTransform(m,cv2.DIST_L2,5);sk=skeletonize(m.astype(bool));ny,nx,eu,ev,off,cy,cx=_trace(sk)
        s.N=np.c_[nx,ny,[r[int(round(a)),int(round(b))] for a,b in zip(ny,nx)]] if len(ny) else np.zeros((0,3));s.E={};s.inc={i:set() for i in range(len(ny))};s.n=0
        for i,(u,v) in enumerate(zip(eu,ev)):
            a,b=off[i],off[i+1];P=np.empty((b-a+2,3));P[0]=s.N[u];P[-1]=s.N[v];P[1:-1,0]=cx[a:b];P[1:-1,1]=cy[a:b];P[1:-1,2]=r[cy[a:b],cx[a:b]];s.add(int(u),int(v),P)
    def add(s,u,v,P):
        L=float(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])).sum());i=s.n;s.n+=1;s.E[i]=(u,v,L,P);s.inc[u].add(i);s.inc[v].add(i);return i
    def deg(s,u): return sum(2 if s.E[i][0]==s.E[i][1] else 1 for i in s.inc[u])
    def rm(s,i): u,v,_,_=s.E.pop(i);s.inc[u].discard(i);s.inc[v].discard(i)
    def limb(s,i):
        """(protrusion beyond the base disc, breadth where it leaves the disc, tip, base) or None."""
        u,v,L,P=s.E[i]
        if u==v: return None
        du,dv=s.deg(u),s.deg(v)
        if (du==1)==(dv==1): return None
        if du==1: t,b,P=u,v,P[::-1]
        else: t,b=v,u
        R=s.N[b,2];p=L+s.N[t,2]-R;c=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))];j=min(np.searchsorted(c,R),len(P)-1);return p,2*P[j,2],t,b
    def sal(s,i,tau,kappa):
        q=s.limb(i)
        if q is None: return None
        p,w,t,b=q;return min(p/tau,p/max(kappa*w,1e-6)) if p>0 else p/tau-1
    def prune(s,tau,kappa):
        H=[]
        for i in list(s.E):
            x=s.sal(i,tau,kappa)
            if x is not None and x<1: heapq.heappush(H,(x,i))
        while H:
            x,i=heapq.heappop(H)
            if i not in s.E: continue
            q=s.limb(i)
            if q is None: continue
            _,_,t,b=q;s.rm(i);s.inc.pop(t,None)
            if len(s.inc[b])==2:
                i1,i2=s.inc[b];a=s.E[i1];c=s.E[i2]
                if a[0]!=a[1] and c[0]!=c[1]:
                    P=a[3] if a[1]==b else a[3][::-1];Q=c[3] if c[0]==b else c[3][::-1];x_=a[0] if a[1]==b else a[1];y_=c[1] if c[0]==b else c[0]
                    s.rm(i1);s.rm(i2);del s.inc[b];j=s.add(x_,y_,np.r_[P,Q[1:]]);z=s.sal(j,tau,kappa)
                    if z is not None and z<1: heapq.heappush(H,(z,j))
        return s
    def joints(s,lam,floor):
        """Group junctions that lie within one another's maximal disc; a group never spans more than that disc."""
        J=[u for u in s.inc if s.deg(u)>2];cl={u:[u] for u in J};of={u:u for u in J}
        for L,i in sorted((e[2],i) for i,e in s.E.items() if e[0]!=e[1] and e[0] in of and e[1] in of):
            u,v=s.E[i][0],s.E[i][1];a,b=of[u],of[v]
            if a==b: continue
            m=cl[a]+cl[b];lim=max(floor,lam*max(s.N[x,2] for x in m));ext=max(np.hypot(*(s.N[x,:2]-s.N[y,:2])) for x in m for y in m)
            if ext<=lim and L<=lim:
                for x in cl[b]: of[x]=a
                cl[a]=m;del cl[b]
        return of
    def adj(s,of=None):
        of=of or {};A={}
        for i,(u,v,L,P) in s.E.items():
            a,b=of.get(u,u),of.get(v,v)
            if a==b: continue
            A.setdefault(a,[]).append((b,L));A.setdefault(b,[]).append((a,L))
        return A
