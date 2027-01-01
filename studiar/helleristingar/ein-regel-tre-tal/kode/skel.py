"""Medial-axis graph of a figure, limb persistence, pruning, junction merging."""
import numpy as np,cv2
from numba import njit
from skimage.morphology import skeletonize
@njit(cache=True)
def _trace(sk):
    """Skeleton pixels -> node clusters and traced edges. Returns nodes(label image), edge list with pixel chains."""
    H,W=sk.shape;nb=np.zeros((H,W),np.int32);DY=(-1,0,1,0,-1,-1,1,1);DX=(0,1,0,-1,-1,1,1,-1)
    # crossing number style neighbour count with m-adjacency (diagonal only if no shared 4-neighbour)
    def nbrs(y,x):
        out=[(0,0)];out.pop()
        for k in range(8):
            yy=y+DY[k];xx=x+DX[k]
            if yy<0 or xx<0 or yy>=H or xx>=W or not sk[yy,xx]: continue
            if k>=4 and (sk[y,xx] or sk[yy,x]): continue
            out.append((yy,xx))
        return out
    ys,xs=np.nonzero(sk)
    for i in range(len(ys)): nb[ys[i],xs[i]]=len(nbrs(ys[i],xs[i]))
    lab=np.zeros((H,W),np.int32);n=0;ny=[0.0];nx=[0.0];ny.pop();nx.pop();jy=[0];jx=[0];jy.pop();jx.pop()
    for i in range(len(ys)):
        y,x=ys[i],xs[i]
        if nb[y,x]>=3 and lab[y,x]==0:
            n+=1;st=[(y,x)];lab[y,x]=n;sy=0.0;sx=0.0;c=0
            while st:
                a,b=st.pop();sy+=a;sx+=b;c+=1
                for q in nbrs(a,b):
                    if nb[q[0],q[1]]>=3 and lab[q[0],q[1]]==0: lab[q[0],q[1]]=n;st.append(q)
            ny.append(sy/c);nx.append(sx/c)
        elif nb[y,x]<=1 and lab[y,x]==0:
            n+=1;lab[y,x]=n;ny.append(float(y));nx.append(float(x))
    seen=np.zeros((H,W),np.bool_);eu=[0];ev=[0];eu.pop();ev.pop();off=[0];cy=[0];cx=[0];cy.pop();cx.pop()
    for i in range(len(ys)):
        y,x=ys[i],xs[i]
        if lab[y,x]==0: continue
        for q in nbrs(y,x):
            a,b=q
            if lab[a,b]!=0:
                if lab[a,b]!=lab[y,x] and lab[a,b]>lab[y,x]:
                    eu.append(lab[y,x]-1);ev.append(lab[a,b]-1);off.append(len(cy))
                continue
            if seen[a,b]: continue
            py,px=y,x;u=lab[y,x]
            s0=len(cy)
            while True:
                seen[a,b]=True;cy.append(a);cx.append(b);nxt=(-1,-1);end=0
                for w in nbrs(a,b):
                    if w[0]==py and w[1]==px: continue
                    if lab[w[0],w[1]]!=0:
                        if not (lab[w[0],w[1]]==u and len(cy)-s0==1): end=lab[w[0],w[1]]
                    elif not seen[w[0],w[1]]: nxt=w
                if end!=0: break
                if nxt[0]<0: end=u;break
                py,px=a,b;a,b=nxt
            eu.append(u-1);ev.append(end-1);off.append(len(cy))
    return np.array(ny),np.array(nx),np.array(eu),np.array(ev),np.array(off),np.array(cy),np.array(cx)
def clean(m,close=2,hole=0.0015,fill=False):
    """Close hairline gaps, keep the main part, drop pinholes. Returns mask, main-part share, n parts, n holes."""
    m=np.pad(m,6)
    if close: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*close+1,)*2))
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    a=s[1:,4];j=a.argmax()+1;share=a.max()/a.sum();parts=int((a>=.02*a.sum()).sum());m=(l==j).astype(np.uint8)
    n2,l2,s2,_=cv2.connectedComponentsWithStats(1-m,connectivity=4);bg=l2[0,0];box=s[j,2]*s[j,3];holes=0
    for k in range(1,n2):
        if k==bg or s2[k,4]==0: continue
        if fill or s2[k,4]<max(6,hole*box): m[l2==k]=1
        else: holes+=1
    if fill: holes=0
    return m,share,parts,holes
def graph(m):
    r=cv2.distanceTransform(m,cv2.DIST_L2,5);sk=skeletonize(m.astype(bool))
    ny,nx,eu,ev,off,cy,cx=_trace(sk)
    R=np.array([r[int(round(a)),int(round(b))] for a,b in zip(ny,nx)]) if len(ny) else np.zeros(0)
    E=[]
    for i,(u,v) in enumerate(zip(eu,ev)):
        py=np.r_[ny[u],cy[off[i]:off[i+1]],ny[v]];px=np.r_[nx[u],cx[off[i]:off[i+1]],nx[v]]
        L=float(np.hypot(np.diff(py),np.diff(px)).sum());rr=r[cy[off[i]:off[i+1]],cx[off[i]:off[i+1]]]
        E.append((int(u),int(v),L,float(rr.mean()) if len(rr) else float(R[u]),np.c_[px,py].astype(np.float32)))
    return np.c_[nx,ny,R],E
class G:
    """Small mutable multigraph for pruning; edge = [u,v,length,meanr,polyline]."""
    def __init__(s,N,E):
        s.N=N;s.E={i:list(e) for i,e in enumerate(E)};s.inc={i:set() for i in range(len(N))}
        for i,e in s.E.items(): s.inc[e[0]].add(i);s.inc[e[1]].add(i)
        s.nx=len(E);s.log=[]
    def deg(s,u): return sum(2 if s.E[i][0]==s.E[i][1] else 1 for i in s.inc[u])
    def rm(s,i):
        e=s.E.pop(i);s.inc[e[0]].discard(i);s.inc[e[1]].discard(i)
    def splice(s,u):
        """Suppress a degree-2 vertex joining two distinct edges."""
        if u in s.inc and len(s.inc[u])==2:
            i,j=s.inc[u];a=s.E[i];b=s.E[j]
            if a[0]==a[1] or b[0]==b[1]: return
            p=a[4] if a[1]==u else a[4][::-1];q=b[4] if b[0]==u else b[4][::-1]
            x=a[0] if a[1]==u else a[1];y=b[1] if b[0]==u else b[0];L=a[2]+b[2];r=(a[3]*a[2]+b[3]*b[2])/max(L,1e-9)
            s.rm(i);s.rm(j);del s.inc[u];k=s.nx;s.nx+=1;s.E[k]=[x,y,L,r,np.r_[p,q]];s.inc[x].add(k);s.inc[y].add(k)
    def limbs(s):
        """Protrusion of every terminal branch beyond the maximal disc at its base."""
        out=[]
        for i,e in s.E.items():
            if e[0]==e[1]: continue
            du,dv=s.deg(e[0]),s.deg(e[1])
            if (du==1)==(dv==1): continue
            t,b=(e[0],e[1]) if du==1 else (e[1],e[0]);out.append((e[2]+s.N[t,2]-s.N[b,2],i,t,b,e[3]))
        return out
    def prune(s,tau,kappa=.5):
        """Remove limbs weakest first until all protrude >= max(tau px, kappa * base radius)."""
        while True:
            L=[(p-max(tau,kappa*s.N[b,2]),p,i,t,b) for p,i,t,b,_ in s.limbs()];L=[x for x in L if x[0]<0]
            if not L: return s
            _,p,i,t,b=min(L);s.log.append(p);s.rm(i);s.inc.pop(t,None);s.splice(b)
    def merge(s,lam=1.0,floor=4.0):
        """Contract internal edges whose ends lie in one maximal disc (one junction seen twice)."""
        while True:
            c=[(e[2],i) for i,e in s.E.items() if e[0]!=e[1] and s.deg(e[0])>2 and s.deg(e[1])>2 and e[2]<max(floor,lam*max(s.N[e[0],2],s.N[e[1],2]))]
            if not c: return s
            _,i=min(c);u,v=s.E[i][0],s.E[i][1];s.rm(i)
            for j in list(s.inc[v]):
                e=s.E[j]
                if e[0]==v:e[0]=u
                if e[1]==v:e[1]=u
                s.inc[u].add(j)
            s.N[u,2]=max(s.N[u,2],s.N[v,2]);del s.inc[v]
def figure_graph(mask,tau=8.0,kappa=.5,lam=1.0,close=2,fill=False,floor=4.0):
    m,share,parts,holes=clean(mask,close,fill=fill);N,E=graph(m);g=G(N,E).prune(tau,kappa);g.merge(lam,floor);g.prune(tau,kappa)
    return g,m,share,parts,holes
