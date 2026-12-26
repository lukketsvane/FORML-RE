import numpy as np,cv2,copy
from skel2 import Tree,body
from form import canon,depth
def plain(A): return {u:[v for v,_ in x] for u,x in A.items()}
def far(A,a):
    D={a:0.};st=[a];par={a:None}
    while st:
        u=st.pop()
        for v,L in A[u]:
            if v not in D: D[v]=D[u]+L;par[v]=u;st.append(v)
    return D,par
def axis_limbs(A,N,contour):
    """Metric axis (longest path, tips' radii included) and its limbs: position along the axis, side, length, breadth-free, tips, own junctions."""
    T=[u for u in A if len(A[u])==1];best=(-1,)
    if len(T)<2: return None
    for a in T:
        D,par=far(A,a)
        for b in T:
            if b!=a and D[b]+N[a,2]+N[b,2]>best[0]: best=(D[b]+N[a,2]+N[b,2],a,b)
    L,a,b=best;D,par=far(A,a);P=[b]
    while par[P[-1]] is not None: P.append(par[P[-1]])
    P=P[::-1];on=set(P);pos={u:int(np.argmin(((contour-N[u,:2])**2).sum(1))) for u in T};n=len(contour);out=[]
    for u in P[1:-1]:
        for v,Lv in A[u]:
            if v in on: continue
            st=[(v,u,Lv)];tips=0;mx=-1;tp=None;tot=0;last={}
            while st:
                x,p,d=st.pop();ch=[(w,l) for w,l in A[x] if w!=p]
                if not ch:
                    tips+=1
                    if d+N[x,2]>mx: mx=d+N[x,2];tp=x
                for w,l in ch: st.append((w,x,d+l));tot+=l
            tot+=Lv;side=1 if (pos[tp]-pos[a])%n<(pos[b]-pos[a])%n else -1
            out.append((round((D[u]+N[a,2])/L,4),side,round((mx-N[u,2])/L,4),tips,u,round(tot/L,4)))
    return L,a,b,sorted(out)
def measure(im,tau=.033,kappa=1.,lam=1.,close=2,seal=0,taus=(.02,.033,.05,.075),full=True):
    f,m,share,parts,holes,sealed=body(im,close,seal);S=max(im.shape)-16;r=dict(share=float(share),parts=parts,holes=holes,sealed=sealed,ink=int(m.sum()),area=int(f.sum()))
    t0=Tree(f);r['multi']={}
    for t in sorted(taus):
        t0.prune(t*S,kappa);of=t0.joints(lam,max(4.,.6*t*S));A=t0.adj(of);p=plain(A);k=sum(len(v)==1 for v in p.values());b=plain(t0.adj())
        r['multi'][t]=(k,canon(p) if k else '.',depth(p) if k else 0,depth(b) if k else 0)
        if abs(t-tau)<1e-9 and full:
            c=max(cv2.findContours(f,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0,:].astype(float);r['maxr']=float(max([t0.N[u,2] for u in t0.inc if t0.inc[u]],default=f.sum()**.5/2))/S
            x=axis_limbs(t0.adj(),t0.N,c) if k>=2 else None
            if x: r['axis']=x[0]/S;r['limbs']=[(a,s,l,n,int(of.get(u,u)),tt) for a,s,l,n,u,tt in x[3]]
            r['len']=float(sum(e[2] for e in t0.E.values()))/S;r['tree']=t0 if full=='keep' else None
    return r
