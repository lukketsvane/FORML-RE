"""Reads the comb of a ship: the longest run of near-parallel limbs on one side of the hull, without the two posts. One line a ship, one line a stroke. Works from the limb table (tips, directions, lengths) and checks it by a second reading: runs of ink along the line through the middles of the strokes."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from deep import *
import cv2
def wrap(a): return (a+np.pi)%(2*np.pi)-np.pi
def comb(g):
    """g: limbs of one figure in outline order -> indices of strokes in order along the hull, axis unit vector u, normal n (the way strokes point)"""
    th=g.dir.values;p=g.p.values;T=g[['x','y']].values;k=len(g);best=None
    for c in np.arange(-np.pi,np.pi,np.pi/18):
        m=np.abs(wrap(th-c))<np.radians(38)
        if m.sum()<3: continue
        # runs of consecutive limbs in outline order, one foreign limb allowed between
        idx=np.where(m)[0];r=[[idx[0]]]
        for j in idx[1:]:
            (r[-1].append(j) if j-r[-1][-1]<=2 else r.append([j]))
        if len(r)>1 and idx[0]+k-idx[-1]<=2: r[0]=r[-1]+r[0];r.pop()
        for q in r:
            if len(q)<3: continue
            sp=np.abs(wrap(th[q]-c)).mean();s=len(q)-sp
            if best is None or s>best[0]: best=(s,q)
    if best is None: return None
    q=np.array(best[1])
    for it in range(3):
        d=np.array([np.cos(th[q]).mean(),np.sin(th[q]).mean()]);d/=np.hypot(*d);M=T[q]-.5*p[q,None]*np.c_[np.cos(th[q]),np.sin(th[q])]
        B=T[q]-p[q,None]*np.c_[np.cos(th[q]),np.sin(th[q])]
        # axis: line through the feet
        c=B-np.median(B,0);u=np.linalg.svd(c-c.mean(0))[2][0]
        if abs(u@d)>.8: return None
        o=np.argsort(M@u);q=q[o];M=M[o];B=B[o]
        # posts
        ch=False
        if len(q)>3:
            med=np.median(p[q[1:-1]])
            for e in (0,-1):
                if len(q)>3 and (p[q[e]]>1.6*med or abs(g.bend.values[q[e]])>.6 and p[q[e]]>1.2*med): q=np.delete(q,e);ch=True
        if not ch: break
    d=np.array([np.cos(th[q]).mean(),np.sin(th[q]).mean()]);n=np.array([-u[1],u[0]]);n=n if n@d>0 else -n
    M=T[q]-.5*p[q,None]*np.c_[np.cos(th[q]),np.sin(th[q])]
    return q,u,n,M
def ras(P,z=1000):
    """P polygons in the 0..1 frame of the limb table (y down)"""
    im=np.zeros((z+80,z+80),np.uint8);cv2.fillPoly(im,[np.round((p*z+40)*16).astype(np.int32) for p in P],1,shift=4);return im
def scan(im,M,u,n,z=1000):
    """runs of ink along the line through the middles, from half a gap before the first to half a gap after the last: centre and width of each, in shares"""
    s=M@u;v=M@n;g=np.median(np.diff(s));t=np.arange(s[0]-.45*g,s[-1]+.45*g,1/z)
    deg=1 if len(s)<5 else 2;c=np.polyfit(s,v,deg);h=np.polyval(c,np.clip(t,s[0],s[-1]))
    X=(t[:,None]*u+h[:,None]*n)*z+40;i=np.round(X).astype(int);ok=((i>=0)&(i<im.shape[0])).all(1);a=np.zeros(len(t),int);a[ok]=im[i[ok,1],i[ok,0]]
    e=np.diff(np.r_[0,a,0]);st=np.where(e==1)[0];en=np.where(e==-1)[0]
    # hair-thin breaks closed
    if len(st)==0: return np.zeros((0,2))
    S=[st[0]];E=[]
    for j in range(1,len(st)):
        if st[j]-en[j-1]<=2: continue
        E.append(en[j-1]);S.append(st[j])
    E.append(en[-1]);S,E=np.array(S),np.array(E);w=(E-S)/z;k=w>.002;return np.c_[(t[0]+(S+E)/2/z)[k],w[k]]
def frame(fid):
    """polygons in the frame of the limb table: x,y tips are in shares of the longest side with a margin"""
    return outline(fid)
