"""Figures grown by the rule itself. alpha: where the next limb goes. c: chance that it copies its nearest neighbour instead of being drawn afresh."""
import sys;sys.path.insert(0,'work')
import numpy as np
W=.034
def resample(C,n):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,C[:,0]),np.interp(t,s,C[:,1])]
def stroke(p,a,l,b,n=14):
    t=np.linspace(0,1,n)[:,None];d=np.array([np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]]);return p+d*l*t+q*b*l*(t**2)
class Fig:
    def __init__(s,r,al,c,limb=(.20,.42),bow=.18):
        s.r=r;s.al=al;s.c=c;s.limb=limb;h=r.uniform(-bow,bow);x=np.linspace(-.5,.5,40);s.E=[[np.c_[x,h*(4*x*x-1)],True,True]];s.L=[]  # curve, first end is a tip, last end is a tip
        s.hist=[s.E[0][0]]
    def add(s,tries=250):
        r=s.r
        for t in range(tries):
            w=np.array([(1-s.al) if (e[1] or e[2]) else s.al for e in s.E]);
            if w.sum()<=0: w=np.ones(len(s.E))
            l=np.array([np.hypot(*np.diff(e[0],axis=0).T).sum() for e in s.E]);ok=l>3.2*W
            if not (w*ok).sum(): return False
            j=r.choice(len(s.E),p=w*ok/(w*ok).sum());C=s.E[j][0];C=resample(C,max(8,int(l[j]/.008)));m=len(C);lo=int(np.ceil(1.6*W/l[j]*m));i=int(r.integers(lo,max(lo+1,m-lo)));p=C[i];g=C[min(i+1,m-1)]-C[max(i-1,0)];th=np.arctan2(g[1],g[0])
            if s.L and r.random()<s.c:
                q=min(s.L,key=lambda x:np.hypot(*(x['p']-p)));side,da,ln,b=q['side'],q['da'],q['l']*np.exp(r.normal(0,.04)),q['b']
                if np.cos(th-q['th'])<0: side=-side;b=b
            else: side=r.choice([-1,1]);da=r.normal(0,.28);ln=float(np.clip(r.lognormal(np.log(s.limb[0]),s.limb[1]),.09,.5));b=r.normal(0,.22)
            N=stroke(p,th+side*(np.pi/2+da),ln,b);far=np.hypot(*(N-p).T)>1.7*W;X=np.vstack([e[0] for e in s.E])
            D=np.sqrt(((N[far][:,None]-X[None])**2).sum(-1)).min() if far.any() else 9
            if D<2.0*W: continue
            e=s.E.pop(j);s.E+=[[C[:i+1],e[1],False],[C[i:],False,e[2]],[N,False,True]];s.L.append(dict(p=p,side=side,da=da,l=ln,b=b,th=th));s.hist.append(N);return True
        return False
def grow_fig(seed,k,al,c,**kw):
    for t in range(60):
        f=Fig(np.random.default_rng([seed,t]),al,c,**kw)
        if all(f.add() for _ in range(k-2)): return f
    return None
def ink(ax,f,x,y,size,color='#111111',w=W,rough=True,z=3,last=None):
    """pecked look: outline of the union of strokes with an uneven edge"""
    import cv2
    X=np.vstack(f.hist);lo=X.min(0)-w;hi=X.max(0)+w;span=(hi-lo).max();N=420;s=N/span;o=(np.array([N,N])-(hi-lo)*s)/2;r=np.random.default_rng(int(abs(X.sum())*1e6)%2**32)
    im=np.zeros((N,N),np.uint8)
    for C in f.hist: cv2.polylines(im,[np.round(((C-lo)*s+o)*16).astype(np.int32)],False,1,max(3,int(round(w*s*r.uniform(.85,1.2)))),cv2.LINE_AA if False else cv2.LINE_8,4)
    n=cv2.GaussianBlur(r.normal(size=(N,N)).astype(np.float32),(0,0),4);n/=n.std();d=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5);m=(cv2.GaussianBlur(d+n*1.2,(0,0),1.2)>0).astype(np.uint8)
    from draw import compound,PathPatch
    cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);P=[(c[::2,0,:]/N-.5)*[1,-1] for c in cs if len(c)>12];ax.add_patch(PathPatch(compound([p*size+[x,y] for p in P]),facecolor=color,edgecolor='none',zorder=z))
if __name__=='__main__':
    from draw import *
    fig=page(200,120);ax=canvas(fig)
    for ci,c in enumerate((0.,1.)):
        for i,al in enumerate((0,.25,.5,.75,1.)):
            for j,k in enumerate((5,8,12,16)):
                f=grow_fig(100*i+j,k,al,c)
                if f: ink(ax,f,10+ci*100+j*24,108-i*23,20)
    fig.savefig('work/t_synth.png',dpi=170)
