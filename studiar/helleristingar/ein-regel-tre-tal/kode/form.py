"""Discrete form of a figure: tree type, plane order of limbs, axis word."""
import numpy as np,cv2,copy
from skel import clean,graph,G
def adj(g):
    A={u:[] for u in g.inc if g.inc[u]}
    for e in g.E.values(): A[e[0]].append(e[1]);A[e[1]].append(e[0])
    return A
def canon(A):
    """AHU code of an unrooted tree rooted at its centre."""
    if not A: return '.'
    deg={u:len(v) for u,v in A.items()};L=[u for u in A if deg[u]<=1];n=len(A);d=dict(deg)
    while n>2:
        N=[];n-=len(L)
        for u in L:
            d[u]=0
            for v in A[u]:
                if d[v]>0:
                    d[v]-=1
                    if d[v]==1: N.append(v)
        L=N
    def code(u,p):
        return '('+''.join(sorted(code(v,u) for v in A[u] if v!=p))+')'
    return min(code(u,None) for u in L)
def depth(A):
    """How many times all limbs must be removed before one unbranched line is left (0 line, 1 one axis, 2 limbs on limbs)."""
    A={u:set(v) for u,v in A.items()};k=0
    while True:
        # suppress degree-2 vertices implicitly: a path has no vertex of degree>2
        if all(len(v)<=2 for v in A.values()): return k
        # remove terminal limbs: leaf plus chain of degree-2 vertices down to the branching vertex
        rm=set()
        for u in A:
            if len(A[u])==1:
                p,c=None,u
                while len(A[c])<=2:
                    rm.add(c);nx=[w for w in A[c] if w!=p]
                    if not nx: break
                    p,c=c,nx[0]
        for u in rm:
            for v in A.pop(u):
                if v in A: A[v].discard(u)
        k+=1
def path(A,g,a,b):
    prev={a:None};st=[a]
    while st:
        u=st.pop()
        if u==b: break
        for v in A[u]:
            if v not in prev: prev[v]=u;st.append(v)
    P=[b]
    while prev[P[-1]] is not None: P.append(prev[P[-1]])
    return P[::-1]
def describe(g,m):
    """Tree code, depth, contour order of tips, main axis with limbs (position, side, length, own leaf count)."""
    A=adj(g);T=[u for u in A if len(A[u])==1];k=len(T)
    out=dict(k=k,code=canon(A) if k else '.',depth=depth(A) if k else 0)
    if k<2: return out
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0,:].astype(float)
    pos={}
    for u in T:
        pos[u]=int(np.argmin(((c-g.N[u,:2])**2).sum(1)))
    # weighted diameter, tip radius included
    EL={}
    for e in g.E.values(): EL[(e[0],e[1])]=EL[(e[1],e[0])]=e[2]
    def far(a):
        D={a:0.0};st=[a]
        while st:
            u=st.pop()
            for v in A[u]:
                if v not in D: D[v]=D[u]+EL[(u,v)];st.append(v)
        return D
    best=(-1,None,None)
    for a in T:
        D=far(a)
        for b in T:
            if b!=a:
                q=D[b]+g.N[a,2]+g.N[b,2]
                if q>best[0]: best=(q,a,b)
    L,a,b=best;P=path(A,g,a,b);D=far(a);on=set(P)
    n=len(c);pa,pb=pos[a],pos[b];limbs=[]
    for u in P[1:-1]:
        for v in A[u]:
            if v in on: continue
            # subtree hanging at u through v
            st=[(v,u,EL[(u,v)])];lv=0;mx=0;tp=None
            while st:
                x,p,d=st.pop();ch=[w for w in A[x] if w!=p]
                if not ch:
                    lv+=1
                    if d+g.N[x,2]>mx: mx=d+g.N[x,2];tp=x
                for w in ch: st.append((w,x,d+EL[(x,w)]))
            t=(pos[tp]-pa)%n;side=1 if t<(pb-pa)%n else -1
            limbs.append((D[u]/D[b] if D[b] else 0,side,(mx-g.N[u,2])/L,lv,len(A[u])))
    limbs.sort();out.update(axis=float(L),limbs=limbs,maxr=float(max(g.N[u,2] for u in A)));return out
def form(mask,tau=8.0,kappa=.5,lam=1.0,close=2,fill=True,taus=(4.,6.,8.,12.,16.)):
    m,share,parts,holes=clean(mask,close);area=int(m.sum())
    r=dict(share=float(share),parts=parts,holes=holes,area=area)
    if fill: m=clean(mask,close,fill=True)[0]
    N,E=graph(m);base=G(N,E);r['farea']=int(m.sum());r['multi']={}
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);r['hull']=float(cv2.contourArea(cv2.convexHull(c)));r['per']=float(cv2.arcLength(c,True))
    (_, (w,h),_)=cv2.minAreaRect(c);r['mar']=(float(max(w,h)),float(min(w,h)))
    ys,xs=np.nonzero(m);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();H=y1-y0+1;W=x1-x0+1
    r['flat']=max(m[y0].sum()/W if H>1 else 0,m[y1].sum()/W,m[:,x0].sum()/H,m[:,x1].sum()/H);r['box']=(int(W),int(H))
    g=G(N,E)
    for t in sorted(taus):
        g.prune(t,kappa);h=copy.deepcopy(g);h.merge(lam,max(4.,t/2));h.prune(t,kappa)
        if t==tau: r.update(describe(h,m));r['g']=h
        A=adj(h);kk=sum(len(v)==1 for v in A.values());r['multi'][t]=(kk,canon(A) if kk else '.',depth(A) if kk else 0)
    return r
