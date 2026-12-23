"""Figures that grow on the page, limb by limb, in the rough hand of cut.py. Every stretch between two joints is a curve; a new limb cuts the stretch it stands on in two."""
import sys;sys.path.insert(0,'work')
import numpy as np
from cut import trace,path,seed,INK
from matplotlib.patches import PathPatch
from scipy.spatial import cKDTree
def along(C): return np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]
def even(C,n): s=along(C);t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,C[:,0]),np.interp(t,s,C[:,1])]
def bent(p,a,l,b,n=20): z=np.linspace(0,1,n)[:,None];d=np.array([np.cos(a),np.sin(a)]);return p+d*l*z+np.array([-d[1],d[0]])*b*l*z**2
class Grow:
    """E stretches (curve, node, node); T the tips in the order they came; last the newest"""
    def __init__(s,r,B=.062,C=None):
        if C is None: x=np.linspace(-.5,.5,40);b=r.uniform(.05,.12)*r.choice([-1,1]);C=np.c_[x,b*(4*x*x-1)+.012*np.sin(9*x+r.uniform(0,6))]
        s.r,s.B,s.E,s.T,s.n,s.last=r,B,[(C,0,1)],[0,1],2,1
    def copy(s): o=object.__new__(Grow);o.__dict__=dict(s.__dict__,E=list(s.E),T=list(s.T));return o
    def deg(s):
        d={}
        for _,u,v in s.E: d[u]=d.get(u,0)+1;d[v]=d.get(v,0)+1
        return d
    def tree(s):
        A={}
        for _,u,v in s.E: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
        return A
    def limb(s,t): return next(j for j,(_,u,v) in enumerate(s.E) if t in (u,v))
    def ink(s): return np.vstack([even(e[0],40) for e in s.E])
    def fits(s,N,gap):
        """N: one or many curves (m, n, 2). How far each stays from what is drawn (0 if too near), how far its tip, and how wide the whole becomes"""
        X=s.ink();K=cKDTree(X);D=K.query(N.reshape(-1,2))[0].reshape(N.shape[:2]);far=np.sqrt(((N-N[:,:1])**2).sum(-1))>1.9*s.B;d=np.where(far,D,9).min(1);lo,hi=np.minimum(N.min(1),X.min(0)),np.maximum(N.max(1),X.max(0));return np.where((d>gap*s.B)&far.any(1),d,0),D[:,-1],(hi-lo).max(1)
    def put(s,j,i,N,C):
        _,u,v=s.E[j];q=s.n;s.E=[e for k,e in enumerate(s.E) if k!=j]+[(C[:i+1],u,q),(C[i:],q,v),(N,q,q+1)];s.n+=2;s.T=s.T+[q+1];s.last=q+1;return True
    def any(s,j=None,L=(.26,.46),tries=140,gap=1.6,turn=.33,room=(.24,.76)):
        """a limb on stretch j, or on one drawn by lot, where there is room for it"""
        r=s.r;j=int(r.integers(len(s.E))) if j is None else j;C,u,v=s.E[j];n=max(16,int(along(C)[-1]/.008));C=even(C,n)
        t=r.uniform(*room,tries);i=np.clip((t*n).astype(int),3,n-4);g=C[i+2]-C[i-2];N=np.stack([bent(C[x],np.arctan2(h[1],h[0])+r.choice([-1,1])*np.pi/2+r.normal(0,turn),r.uniform(*L),r.normal(0,.22)) for x,h in zip(i,g)]);D,tip,w=s.fits(N,gap)
        if not D.any(): return False
        q=np.minimum(D,2.8*s.B)*4+np.minimum(tip,.3)*1.2-1.4*np.maximum(w-1.05,0)-abs(t-.5)*.3+r.normal(0,.03,tries);b=int(np.argmax(np.where(D>0,q,-9)));return s.put(j,i[b],N[b],C)
    def end(s,**k):
        """a limb on a limb"""
        d=s.deg();J=[j for j,(_,u,v) in enumerate(s.E) if min(d[u],d[v])==1];return s.any(J[s.r.integers(len(J))],**{**dict(room=(.35,.75),turn=.25),**k})
    def beside(s,step=2.5,tries=30):
        """a limb beside the last one, like it in length and direction"""
        r=s.r;N,u,v=s.E[s.limb(s.last)];q=u if v==s.last else v;N=N if u==q else N[::-1];K=[j for j,(_,a,b) in enumerate(s.E) if q in (a,b) and s.last not in (a,b)];r.shuffle(K)
        for z in range(tries):
            j=K[z%2];C,a,b=s.E[j];n=max(16,int(along(C)[-1]/.008));C=even(C,n);d=int(step*s.B/along(C)[-1]*n)
            if d>n-6: d=n//2
            i=d if a==q else n-1-d;M=C[i]+(N-N[0])*r.normal(1,.07);D,_,_=s.fits(M[None],1.25)
            if D[0]: return s.put(j,i,M,C)
        return False
    def lose(s,t):
        """take the limb with tip t away and heal the line it stood on; returns its curve"""
        C,u,v=s.E[s.limb(t)];q=u if v==t else v;s.E=[e for e in s.E if t not in e[1:]];I=[e for e in s.E if q in e[1:]];s.E=[e for e in s.E if q not in e[1:]];(A,a,b),(D,c,d)=I;P,a=(A,a) if b==q else (A[::-1],b);Q,d=(D,d) if c==q else (D[::-1],c);s.E.append((np.r_[P,Q[1:]],a,d));s.T=[x for x in s.T if x!=t];s.last=s.T[-1] if s.last==t else s.last;return C if v==t else C[::-1]
    def box(s): X=np.vstack([e[0] for e in s.E]);lo,hi=X.min(0),X.max(0);return (lo+hi)/2,(hi-lo).max()+s.B
    def show(s,ax,x,y,size,sd=0,frame=None,color=INK,new=None,only=None,rough=1.3,thick=1.,z=3,N=900,edge=1.1,gone=None):
        """size in mm is the side of the frame. new: that limb is cut free of the rest by a white line, or drawn in another colour"""
        c,w=frame or s.box();r=lambda *a:np.random.default_rng(seed(sd,*a));add=lambda P,f,e='none',l=0,h=0:ax.add_patch(PathPatch(path([p*size+[x,y] for p in P]),facecolor=f,edgecolor=e,lw=l,joinstyle='round',zorder=z+h));H=[(0,0,e[0]) for e in s.E if new is None or new not in e[1:]]
        if gone is not None: add(trace([(0,0,gone[int(len(gone)*.12):])],s.B*thick,r('gone'),N=N,rough=rough,frame=(c,w))[0],'#cfcfcf',h=-1)
        add(trace(H,s.B*thick,r('old'),N=N,rough=rough,frame=(c,w))[0],color)
        if new is not None:
            C,u,v=s.E[s.limb(new)];C=C if v==new else C[::-1];k=max(1,int(np.searchsorted(along(C),.5*s.B*thick)))if edge else 0;q=trace([(0,0,C[k:])],s.B*thick*1.03,r('new'),N=N,rough=rough,frame=(c,w))[0]
            if edge: add(q,color,'white',edge,1);add(q,color,h=2)
            else: add(q,only or INK,h=1)
def head(sd,top=16):
    """the figure at the head of the sections: from two limbs to top, each new limb on a stretch drawn by lot"""
    for t in range(12):
        r=np.random.default_rng([sd,t]);g=Grow(r,B=.058);S=[g.copy()]
        while len(g.T)<top:
            k=len(g.T);l=.44*k**-.28;j=int(r.integers(len(g.E)))
            if not (g.any(j,L=(.55*l,1.15*l)) or g.any(j,L=(.3*l,.7*l),gap=1.2,tries=300)): break
            S.append(g.copy())
        else: return S
if __name__=='__main__':
    from draw import page,canvas,plt
    import time;t0=time.time();fig=page(10*34,4*34);ax=canvas(fig);q=0
    for sd in range(1,60):
        S=head(sd)
        if S is None: continue
        f=S[-1].box()
        for k,dy in ((8,0),(16,-34)): S[k-2].show(ax,17+(q%10)*34,136-17-(q//10)*68+dy,30,sd,frame=f,N=300)
        ax.text(2+(q%10)*34,136-3-(q//10)*68,str(sd),fontsize=8);q+=1
        if q==20 or time.time()-t0>45: break
    fig.savefig('work/figs/_heads.png',dpi=100);print(q,sd,round(time.time()-t0,1),'s')
