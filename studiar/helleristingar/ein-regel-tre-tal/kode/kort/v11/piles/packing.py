"""A crowd: figures laid close in one another's gaps inside a given outline, each with the same room. The outline has as much room as there are figures, so it is the number that is seen."""
import numpy as np,cv2,time
def mask(P,s,px,ang=0.,pad=2):
    """filled picture of polygons at s mm, px points to the mm, turned by ang"""
    if ang: c,d=np.cos(ang),np.sin(ang);P=[p@np.array([[c,d],[-d,c]]) for p in P]
    X=np.vstack(P);lo,hi=X.min(0),X.max(0);m=(lo+hi)/2;w,h=((hi-lo)*s*px).astype(int)+2*pad+2;M=np.zeros((h,w),np.uint8);c=np.array([w/2,h/2])
    for p in P: q=(p-m)*[1,-1];cv2.fillPoly(M,[np.round(q*s*px*16+c*16-8).astype(np.int32)],1,shift=4)
    return M
def room(P):
    X=np.vstack(P).astype(np.float32);H=cv2.contourArea(cv2.convexHull(X));D=cv2.dilate(np.pad(mask(P,1.,120),8),np.ones((17,17),np.uint8)).sum()/120**2;return (H*D)**.5
class Crowd:
    """R: the outline as a picture (1 inside), y down. P: polygons (y up). xy: where each begins (mm, y down). lo,hi: the stretch across that belongs to each. a: room for each, mm2"""
    def __init__(s,R,px,P,xy,lo,hi,a,rng,gap=.3,start=.8,tilt=0.,reach=1.,most=1.6,soft=.55,edge=.6,spread=.10,wall=None):
        s.px,s.P,s.lo,s.hi,s.rng,s.tilt,s.n=px,P,lo,hi,rng,tilt,len(P);s.rm=np.array([room(p) for p in P]);b=np.sqrt(a/s.rm);s.base=np.minimum(b,most*np.median(b));s.g=np.full(s.n,start);s.xy=xy.copy().astype(float);s.home=xy.copy().astype(float);s.th=np.zeros(s.n);s.spread=spread
        s.PAD=int(9*px);Hh,Ww=R.shape;s.O=np.zeros((Hh+2*s.PAD,Ww+2*s.PAD),np.float32);s.B=np.zeros_like(s.O);o=np.ones(s.O.shape,np.uint8);o[s.PAD:s.PAD+Hh,s.PAD:s.PAD+Ww]=1-R;d=cv2.distanceTransform(o,cv2.DIST_L2,5)/px;s.out=np.minimum(d/edge,2.).astype(np.float32);f=np.zeros_like(s.out);f[s.PAD+Hh:]=1;
        if wall is not None: f[:,:s.PAD]=f[:,s.PAD+Ww:]=1;f[s.PAD:s.PAD+Hh,s.PAD:s.PAD+Ww]=np.maximum(f[s.PAD:s.PAD+Hh,s.PAD:s.PAD+Ww],wall)   # 1 where nothing may stand
        s.out+=f*14*np.minimum(1.,d/.12);s.outB=cv2.GaussianBlur(o.astype(np.float32),(0,0),soft*px)
        s.k=max(1,int(round(gap*px)));s.el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*s.k+1,2*s.k+1));s.r=int(reach*px);s.sg=soft*px;s.b=int(np.ceil(2.2*s.sg));s.dy,s.dx=np.mgrid[-s.r:s.r+1,-s.r:s.r+1];s.A=[s.ms(i) for i in range(s.n)]
        for i in range(s.n): s.stamp(i,1.)
    def ms(s,i,t=None,g=None): return mask(s.P[i],s.base[i]*(s.g[i] if g is None else g),s.px,s.th[i] if t is None else t)
    def box(s,i,M,xy=None): c=np.round((s.xy[i] if xy is None else xy)*s.px).astype(int)+s.PAD;h,w=M.shape;return c[1]-h//2,c[0]-w//2,h,w
    def stamp(s,i,v):
        M=s.A[i];y,x,h,w=s.box(i,M);k=s.k;s.O[y-k:y+h+k,x-k:x+w+k]+=v*cv2.dilate(np.pad(M,k),s.el);b=s.b;s.B[y-b:y+h+b,x-b:x+w+b]+=v*cv2.GaussianBlur(np.pad(M,b).astype(np.float32),(0,0),s.sg)
    def look(s,i,M,xy=None,r=None):
        """the cost of standing at every place nearby: touching, crowding, straying from the stretch that is its own"""
        r=s.r if r is None else r;p=s.xy[i] if xy is None else xy;y,x,h,w=s.box(i,M,p);sl=np.s_[y-r:y+h+r,x-r:x+w+r];T=M.astype(np.float32);m=M.sum();hit=cv2.matchTemplate((s.O[sl]>.5).astype(np.float32),T,cv2.TM_CCORR)/m;ou=cv2.matchTemplate(s.out[sl],T,cv2.TM_CCORR)/m;cr=cv2.matchTemplate(s.B[sl]+s.outB[sl]*.12,T,cv2.TM_CCORR)/m
        dy,dx=(s.dy,s.dx) if r==s.r else np.mgrid[-r:r+1,-r:r+1];X=p[0]+dx/s.px;Y=p[1]+dy/s.px;return 100*np.maximum(hit,0)+40*ou+6*cr+3*np.maximum(0,np.maximum(s.lo[i]-X,X-s.hi[i]))**2+.012*((X-s.home[i,0])**2+(Y-s.home[i,1])**2)+.02*(dx**2+dy**2)/s.px**2,hit,ou
    def sweep(s,grow=1.01,give=.995,turn=True):
        touch=np.zeros(s.n,bool);med=np.median(s.g)
        for i in s.rng.permutation(s.n):
            s.stamp(i,-1.);opts=[(s.th[i],s.A[i])]
            if s.tilt and turn: q=float(np.clip(s.th[i]+s.rng.normal(0,s.tilt/2),-s.tilt,s.tilt));opts.append((q,s.ms(i,q)))
            pick=None
            for t,M in opts:
                c,hit,ou=s.look(i,M);j=np.unravel_index(np.argmin(c),c.shape);v=c[j]+.4*(t/max(s.tilt,1e-9))**2
                if pick is None or v<pick[0]-1e-6: pick=(v,j,t,M,hit[j])
            _,j,t,M,h=pick;s.xy[i]+=np.array([s.dx[j],s.dy[j]])/s.px;s.th[i]=t;s.A[i]=M;touch[i]=h>.003
            if not touch[i] and s.g[i]<med*(1+s.spread):
                g=s.g[i]*grow;M=s.ms(i,g=g);y,x,hh,w=s.box(i,M)
                if (s.O[y:y+hh,x:x+w]>.5)[M>0].mean()<.003 and s.out[y:y+hh,x:x+w][M>0].mean()<.12: s.g[i]=g;s.A[i]=M
            elif touch[i] and s.g[i]>med*(1-s.spread): s.g[i]*=give;s.A[i]=s.ms(i)
            s.stamp(i,1.)
        return touch
    def swaps(s,m):
        """two change places when both fit better so"""
        won=0
        for _ in range(m):
            i,j=s.rng.integers(0,s.n,2)
            if i==j or not (s.lo[i]-.5<=s.xy[j,0]<=s.hi[i]+.5 and s.lo[j]-.5<=s.xy[i,0]<=s.hi[j]+.5): continue
            s.stamp(i,-1.);s.stamp(j,-1.);r=int(.5*s.px);q=[s.look(a,s.A[a],s.xy[a],r)[0] for a in (i,j)];s.home[[i,j]]=s.home[[j,i]];q+=[s.look(a,s.A[a],s.xy[b],r)[0] for a,b in ((i,j),(j,i))];s.home[[i,j]]=s.home[[j,i]];old=q[0][r,r]+q[1][r,r];new=q[2].min()+q[3].min()
            if new<old-.05:
                won+=1;d=[np.unravel_index(np.argmin(c),c.shape) for c in q[2:]];pi,pj=s.xy[i].copy(),s.xy[j].copy();s.xy[i]=pj+(np.array(d[0])[::-1]-r)/s.px;s.xy[j]=pi+(np.array(d[1])[::-1]-r)/s.px;s.home[[i,j]]=s.home[[j,i]]
            s.stamp(i,1.);s.stamp(j,1.)
        return won
    def run(s,seconds=70,say=True,every=20,swap=.5):
        t0=time.time();k=0
        while time.time()-t0<seconds:
            fast=time.time()-t0<seconds*.75;touch=s.sweep(1.012 if fast else 1.004,.996 if fast else .985);won=s.swaps(int(swap*s.n)) if fast and swap else 0;k+=1
            if say and k%every==0: print(k,'touching',int(touch.sum()),'size',np.round(np.percentile(s.g,[5,50,95]),3),'swapped',won,round(time.time()-t0,1),'s',flush=True)
        for _ in range(140):
            bad=0
            for i in s.rng.permutation(s.n):
                s.stamp(i,-1.);y,x,h,w=s.box(i,s.A[i])
                if (s.O[y:y+h,x:x+w]>.5)[s.A[i]>0].mean()>.003: bad+=1;s.g[i]*=.99;s.A[i]=s.ms(i)
                s.stamp(i,1.)
            if not bad: break
        if say: print('end: touching',bad,'size',np.round(np.percentile(s.g,[0,5,50,95]),3),'inked',round(float(sum(a.sum() for a in s.A)/s.px**2),1),'mm2')
        return s.xy,s.base*s.g,s.th
