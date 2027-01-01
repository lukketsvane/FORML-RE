"""The hand the reader sees throughout: figures cut roughly, as with a knife or a stone. Every one is drawn from its form, and comes out as a vector outline."""
import sys,zlib;sys.path.insert(0,'work')
import numpy as np,cv2
from trees import parse
from matplotlib.path import Path
from matplotlib.patches import PathPatch
INK='#111111'
def lay(code,r,bend=.35,jit=.18,spread=1.25,tries=600,w=(.026,.046),lim=(.45,1.7),shape=None):
    """a plane drawing of the tree: every joint spreads its limbs evenly, a little off; the limbs bend. Drawn again until limbs keep apart. shape: wanted breadth over height"""
    A=code if isinstance(code,dict) else parse(code);J=[u for u in A if len(A[u])>1]
    if not J: J=[next(iter(A))]
    best=None
    for _ in range(tries):
        root=J[r.integers(len(J))] if len(J)<6 else max(J,key=lambda u:-ecc(A,u)) if r.random()<.5 else J[r.integers(len(J))]
        P={root:np.zeros(2)};seg=[];th=r.uniform(0,2*np.pi);st=[];nb=list(A[root]);r.shuffle(nb);n=len(nb)
        for j,v in enumerate(nb): st.append((v,root,th+2*np.pi*(j+r.uniform(-jit,jit))/n))
        while st:
            v,u,a=st.pop();inner=len(A[v])>1;l=r.uniform(.5,1.) if inner else np.clip(r.lognormal(np.log(.8),.4),*lim);b=r.normal(0,bend);t=np.linspace(0,1,13)[1:,None]
            d=np.array([np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]]);C=P[u]+d*l*t+q*b*l*t*(1-t);P[v]=C[-1];seg.append((u,v,np.r_[[P[u]],C]))
            ch=[x for x in A[v] if x!=u];r.shuffle(ch);m=len(ch);e=C[-1]-C[-2];a2=np.arctan2(e[1],e[0])
            for j,x in enumerate(ch): st.append((x,v,a2+(np.pi*spread*((j+.5)/m-.5) if m>1 else 0)+r.uniform(-.2,.2)))
        X=np.vstack([s[2] for s in seg]);sc=np.ptp(X,0).max();br=r.uniform(*w)*sc;ok=True
        for i in range(len(seg)):
            for j in range(i):
                a,b=seg[i],seg[j];sh=set(a[:2])&set(b[:2]);D=np.sqrt(((a[2][:,None]-b[2][None])**2).sum(-1))
                if (not sh and D.min()<2.1*br) or (sh and np.hypot(*(a[2][-1]-b[2][-1]))<2.6*br and a[1]!=b[0] and b[1]!=a[0]): ok=False;break
            if not ok: break
        if ok:
            if shape is None: return seg,br
            g=np.ptp(X,0);s=abs(np.log(g[0]/g[1]/shape))
            if best is None or s<best[0]: best=(s,seg,br)
            if s<.12: break
    return best[1:] if best else None
def ecc(A,u):
    D={u:0};st=[u]
    while st:
        x=st.pop()
        for v in A[x]:
            if v not in D: D[v]=D[x]+1;st.append(v)
    return max(D.values())
def trace(seg,br,r,N=900,pad=24,rough=1.,thick=1.,frame=None):
    """the drawn limbs as one rough outline, longest side 1, centred, y up; also the scale used, so that limbs can be told apart"""
    X=np.vstack([s[2] for s in seg]);lo=X.min(0)-br/2;span=X.max(0)+br/2-lo
    if frame: lo=frame[0]-frame[1]/2;span=np.array([frame[1]]*2)
    s=(N-2*pad)/span.max();o=(N-span*s)/2;im=np.zeros((N,N),np.uint8);W={}
    for u,v,C in seg:
        W[(u,v)]=max(3,int(round(br*s*thick*r.uniform(.8,1.25))));cv2.polylines(im,[np.round(((C-lo)*s+o)*16).astype(np.int32)],False,1,W[(u,v)],cv2.LINE_8,4)
    n=cv2.GaussianBlur(r.normal(size=(N,N)).astype(np.float32),(0,0),N/110);n/=n.std();d=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5);m=(d+n*rough*N/330>0).astype(np.uint8)
    k,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);m=np.isin(l,1+np.nonzero(st[1:,4]>.2*st[1:,4].max())[0]).astype(np.uint8);f=lambda q:(np.asarray(q,float)-N/2)/span.max()/s*np.array([1,-1])
    return [f(c[:,0,:]) for c in cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(c)>20],(lambda q:f((np.asarray(q)-lo)*s+o)),W,m
def smooth(p,eps=.0016): return cv2.approxPolyDP(p.astype(np.float32)[:,None],eps,True)[:,0].astype(float)
def path(P):
    V=[];C=[]
    for i,p in enumerate(sorted(P,key=lambda p:-abs(_area(p)))):
        q=smooth(p)
        if len(q)<3: continue
        if (_area(q)>0)!=(i==0): q=q[::-1]
        V.append(np.r_[q,q[:1]]);C+=[Path.MOVETO]+[Path.LINETO]*(len(q)-1)+[Path.CLOSEPOLY]
    return Path(np.vstack(V),C)
def _area(p): x,y=p[:,0],p[:,1];return .5*float((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())
def seed(*a): return zlib.crc32(repr(a).encode())
def cut(ax,code,x,y,size,s=0,color=INK,z=3,rot=0.,flip=False,rough=1.,thick=1.,**kw):
    """one figure, cut from its form, longest side `size`, centred at x,y"""
    r=np.random.default_rng(seed(code,s));q=lay(code,r,**kw);P,*_=trace(q[0],q[1],r,rough=rough,thick=thick)
    if flip: P=[p*[-1,1] for p in P]
    if rot: R=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]]);P=[p@R.T for p in P]
    ax.add_patch(PathPatch(path([p*size+[x,y] for p in P]),facecolor=color,edgecolor='none',lw=0,zorder=z))
def history(k,rule,r):
    """a figure grown limb by limb from a line: 'ends', 'anywhere' or 'again', or shares of the three. Returns the tree, the tips in order, and for every step the stretches there are"""
    A={0:[1],1:[0]};T=[0,1];last=1;sh=dict(ends=(1,0,0),anywhere=(0,1,0),again=(0,0,1)).get(rule,rule)
    for n in range(3,k+1):
        q=r.choice(3,p=sh)
        if n==3 or q==1: E=[(u,v) for u in A for v in A[u] if u<v];u,v=E[r.integers(len(E))]
        elif q==0: u=T[r.integers(len(T))];v=A[u][0]
        else: u=A[last][0];o=[v for v in A[u] if v!=last];v=o[r.integers(len(o))]
        x=max(A)+1;y=x+1;A[u][A[u].index(v)]=x;A[v][A[v].index(u)]=x;A[x]=[u,v,y];A[y]=[x];T.append(y);last=y
    return A,T
def upto(seg,A,T,n):
    """the parts of a finished drawing that are there when the first n tips are: [(limb of the newest?, curve)]"""
    def way(a,b):
        pr={a:None};st=[a]
        while st:
            u=st.pop()
            for v in A[u]:
                if v not in pr: pr[v]=u;st.append(v)
        o=[];u=b
        while pr[u] is not None: o.append(frozenset((u,pr[u])));u=pr[u]
        return o
    old=set();[old.update(way(T[0],t)) for t in T[1:n-1]];new=set(way(T[0],T[n-1]))-old if n>2 else set()
    return [(frozenset((u,v)) in new,u,v,C) for u,v,C in seg if frozenset((u,v)) in old|new or n==2 and frozenset((u,v)) in set(way(T[0],T[1]))]
def grown(ax,k,rule,s,xy,size,steps,old='#8a8a8a',new=INK,rough=1.,thick=1.,z=3,rot=0.,**kw):
    """one figure at each of the steps, the newest limb dark, drawn once and shown as it grows"""
    r=np.random.default_rng(seed('grown',rule,k,s));A,T=history(k,rule,r);seg,br=lay(A,r,**kw);X=np.vstack([q[2] for q in seg]);c=(X.min(0)+X.max(0))/2;w=np.ptp(X,0).max()+br
    for (x,y),n in zip(xy,steps):
        P=upto(seg,A,T,n);R=np.random.default_rng(seed('edge',rule,k,s))
        for dark in (False,True):
            q=[(u,v,C) for d,u,v,C in P if d==dark]
            if not q: continue
            o,_,_,_=trace(q,br,np.random.default_rng(seed('edge',s,n if dark else 0)),rough=rough,thick=thick,frame=(c,w));ax.add_patch(PathPatch(path([p*size+[x,y] for p in o]),facecolor=new if dark or n==2 else old,edgecolor='none',lw=0,zorder=z+dark))
if __name__=='__main__':
    from draw import *;from base import forms
    from trees import level
    fig=page(141,66);ax=canvas(fig)
    for j,rule in enumerate(('anywhere','ends','again')): grown(ax,12,rule,3,[(9+13.6*i,54-21*j) for i in range(10)],17,range(3,13),spread=1.3,w=(.03,.03),tries=3000);ax.text(0,65-21*j,rule,fontsize=7.5,style='italic',va='top')
    fig.savefig('work/figs/_cut.pdf');fig.savefig('work/figs/_cut.png',dpi=220)
