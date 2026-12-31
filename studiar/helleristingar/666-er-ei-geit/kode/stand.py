"""the goat stands up and is the man: the same lines, swung round.  First and last are the real carvings, the steps between are drawn."""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from read3 import *
from shapely.geometry import Point
from shapely.ops import unary_union
def frame_of(i):
    m=np.pad(mask(i),6);ys,xs=np.nonzero(m);lo=np.array([xs.min(),ys.min()]);hi=np.array([xs.max()+1,ys.max()+1]);s=max(hi-lo);c=(lo+hi)/2
    return lambda p:(np.asarray(p,float)+.5-c)/s*[1,-1]
def smoothline(p,sg=2.):
    q,L=even(np.asarray(p,float))
    if L<6: return q
    k=int(3*sg)+1;g=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);g/=g.sum();k=min(k,len(q)-1);g=g[len(g)//2-k:len(g)//2+k+1];g/=g.sum();z=np.pad(q,((k,k),(0,0)),mode='reflect',reflect_type='odd');return np.c_[np.convolve(z[:,0],g,'valid'),np.convolve(z[:,1],g,'valid')]
M=61                                                                                       # points on every line
def limbs(i,**kw):
    """the reading as lines from joint to joint: points, and half the thickness at every point"""
    R=read(mask(i),**kw);T=frame_of(i);cl=R['cl'];dt=cv2.distanceTransform((cl>0).astype(np.uint8),cv2.DIST_L2,5);m=np.pad(mask(i),6);ys,xs=np.nonzero(m);s=max(np.ptp(xs),np.ptp(ys))+1;c=10**6;E={}
    for (u,v,B),q in zip(R['E'],R['path']):
        q=np.asarray(q,float);ids=[u];cut=[0]
        for b in B: c+=1;ids.append(c);cut.append(int(np.hypot(*(q-b).T).argmin()))
        ids.append(v);cut.append(len(q)-1);H,W=dt.shape
        qs=smoothline(q,2.);r=dt[np.clip(q[:,1].round().astype(int),0,H-1),np.clip(q[:,0].round().astype(int),0,W-1)]/s;r=cv2.GaussianBlur(r.reshape(-1,1).astype(np.float32),(1,0),0,sigmaY=2.).ravel() if False else r
        if len(qs)!=len(q): qs=q
        for a,b,x,y in zip(ids,ids[1:],cut,cut[1:]): E[(a,b)]=(T(qs[x:y+1]),r[x:y+1])
    return R['A'],E
def even_(p,r,n=M):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.linspace(0,d[-1],n);return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],np.interp(t,d,r)
def outward(A,E,a,b):
    p,r=E[(a,b)] if (a,b) in E else tuple(z[::-1] for z in E[(b,a)]);return even_(p,r)
def chain(A,E,a,b):
    """a limb from joint a, over its bends, to the next joint or end: one run of points"""
    out=[outward(A,E,a,b)];u,v=a,b
    while len(A[v])==2: w=[x for x in A[v] if x!=u][0];out.append(outward(A,E,v,w));u,v=v,w
    return out,v
def plan(i,root_no=666):
    """neck, then head, two horns or arms, the back; at its end two straight limbs and a bent one"""
    A,E=limbs(i);u=[u for u in A if number(held(A,u))==root_no][0];K={}
    for v in A[u]:
        n=number(held(A,v,u));c,e=chain(A,E,u,v)
        K.setdefault({1:'head',2:'arm',12:'back'}[n],[]).append((c,e,v))
    c,e,v=K['back'][0];h=e if len(A[v])>2 else e;prev=[x for x in A[h]]
    K2={'head':K['head'][0][0],'arms':[k[0] for k in K['arm']],'back':c}
    legs=[]
    # the joint at the far end of the back
    path=[u,v];
    while len(A[path[-1]])==2: path.append([x for x in A[path[-1]] if x!=path[-2]][0])
    h,p=path[-1],path[-2]
    for w in A[h]:
        if w!=p: n=number(held(A,w,h));legs.append((n,chain(A,E,h,w)[0]))
    K2['straight']=[c for n,c in legs if n==1];K2['bent']=[c for n,c in legs if n==2][0];return K2
def one(run):
    """join the pieces of a limb into one run of 2M points, the bend always in the middle"""
    if len(run)==1: p,r=run[0];return even_(p,r,2*M)
    a,b=run[0],run[1];p=np.vstack([a[0],b[0]]);r=np.r_[a[1],b[1]];return p,r
def turn(p):
    d=np.diff(p,axis=0);l=np.hypot(*d.T);k=l<1e-9
    a=np.unwrap(np.arctan2(d[:,1],d[:,0]));
    if k.any(): j=np.flatnonzero(~k);a=np.interp(np.arange(len(a)),j,a[j])
    return a,l
class Limb:
    """a limb of the first drawing and the same limb of the second, and everything between"""
    def __init__(s,A,B,sweep=None):
        (s.p,s.r),(s.q,s.t)=A,B;s.a,s.l=turn(s.p);s.b,s.m=turn(s.q);d=np.median(s.b-s.a);k=np.round(d/(2*np.pi));s.b=s.b-2*np.pi*k
        if sweep is not None:                                                                # which way round to swing
            d=np.median(s.b-s.a)
            if sweep>0 and d<0: s.b=s.b+2*np.pi
            if sweep<0 and d>0: s.b=s.b-2*np.pi
    def at(s,t,start):
        a=(1-t)*s.a+t*s.b;l=(1-t)*s.l+t*s.m;p=np.vstack([start,start+np.cumsum(np.c_[np.cos(a)*l,np.sin(a)*l],0)]);return p,(1-t)*s.r+t*s.t
def match(goat,man):
    G,H=plan(goat),plan(man);f=lambda c:np.vstack([x[0] for x in c])
    ga=sorted(G['arms'],key=lambda c:np.hypot(*np.diff(f(c),axis=0).T).sum())                # inner horn first
    ha=sorted(H['arms'],key=lambda c:f(c)[:,0].mean())                                       # left arm first
    gl=sorted(G['straight'],key=lambda c:f(c)[-1][0]);hl=sorted(H['straight'],key=lambda c:f(c)[-1][0])
    return dict(head=Limb(one(G['head']),one(H['head'])),a0=Limb(one(ga[0]),one(ha[0])),a1=Limb(one(ga[1]),one(ha[1])),back=Limb(one(G['back']),one(H['back'])),l0=Limb(one(gl[0]),one(hl[0])),l1=Limb(one(gl[1]),one(hl[1])),tail=Limb(one(G['bent']),one(H['bent']))),G,H
def pose(L,t,n0,n1):
    neck=(1-t)*n0+t*n1;o={}
    for k in ('head','a0','a1','back'): o[k]=L[k].at(t,neck)
    hip=o['back'][0][-1]
    for k in ('l0','l1','tail'): o[k]=L[k].at(t,hip)
    return o
def flesh(o,keys,k=1.,step=1,simp=.0004):
    """the shape: every line with its own thickness"""
    from shapely.geometry import LineString
    U=[]
    for key in keys:
        p,r=o[key];r=np.maximum(r,.004)
        for j in range(0,len(p)-1,step):
            a,b=Point(p[j]).buffer(r[j],16),Point(p[min(j+step,len(p)-1)]).buffer(r[min(j+step,len(p)-1)],16);U.append(a.union(b).convex_hull)
    return unary_union(U).simplify(simp)
