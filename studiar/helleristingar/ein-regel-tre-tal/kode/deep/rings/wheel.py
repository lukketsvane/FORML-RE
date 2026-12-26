"""wheels by shape. One round piece holds nearly all the ink. From the point where the spokes meet, look out: the number of walls crossed on circles half way to the rim is the number of spokes."""
from lib import *
from read import raster
import cv2
def wheel(im):
    """im 512 raster -> (spokes, how surely, roundness, hub, angles) or None"""
    n,L,st,_=cv2.connectedComponentsWithStats(im,connectivity=8);b=1+int(np.argmax(st[1:,4]));
    if st[b,4]<.7*st[1:,4].sum(): return None
    a=(L==b).astype(np.uint8);C,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(C,key=cv2.contourArea);A=cv2.contourArea(c);h=cv2.contourArea(cv2.convexHull(c))
    if A/h<.86 or len(c)<50: return None
    # take off what sticks out of the disc
    f=np.zeros_like(a);cv2.drawContours(f,[c],-1,1,-1);r=int(.12*np.sqrt(A));g=cv2.copyMakeBorder(f,80,80,80,80,cv2.BORDER_CONSTANT,value=0);g=(cv2.distanceTransform(g,cv2.DIST_L2,5)>r).astype(np.uint8);fo=(cv2.distanceTransform(1-g,cv2.DIST_L2,5)<=r).astype(np.uint8)[80:-80,80:-80]
    if not g.any() or fo.sum()<.93*A: return None
    (cx,cy),(w,hh),t=cv2.fitEllipse(max(cv2.findContours(fo,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea))
    if min(w,hh)/max(w,hh)<.6: return None
    e=np.zeros_like(a);cv2.ellipse(e,((cx,cy),(w,hh),t),1,-1);iou=(e&fo).sum()/(e|fo).sum()
    if iou<.92: return None
    # fields of the wheel, all things small filled or dropped
    m,B,sb,cb=cv2.connectedComponentsWithStats((1-a)&f,connectivity=4);db=cv2.distanceTransform(1-a,cv2.DIST_L2,5);F=[j for j in range(1,m) if sb[j,4]>=150 and (db[sb[j,1]:sb[j,1]+sb[j,3],sb[j,0]:sb[j,0]+sb[j,2]]*(B[sb[j,1]:sb[j,1]+sb[j,3],sb[j,0]:sb[j,0]+sb[j,2]]==j)).max()>=3.5]
    if len(F)<2: return None
    # look from candidate hubs near the middle
    T=np.linspace(0,2*np.pi,720,endpoint=False);ct,sn=np.cos(np.radians(t)),np.sin(np.radians(t));best=None;ex,ey=cx+w/2*np.cos(T)*ct-hh/2*np.sin(T)*sn,cy+w/2*np.cos(T)*sn+hh/2*np.sin(T)*ct;Q=np.array((.3,.36,.42,.48,.54,.6))[:,None]
    for dx in np.linspace(-.18,.18,7):
        for dy in np.linspace(-.18,.18,7):
            hx=cx+dx*w;hy=cy+dy*hh;V=a[np.clip((hy*(1-Q)+Q*ey).round().astype(int),0,511),np.clip((hx*(1-Q)+Q*ex).round().astype(int),0,511)]>0
            U=V&~np.roll(V,1,1);N=U.sum(1).tolist();c0=Counter(N).most_common(1)[0]
            if c0[0]<2 or c0[1]<3 or (best and c0[1]<best[0][0]): continue
            Z=[]
            for v,u,k in zip(V,U,N):
                if k!=c0[0]: continue
                on=np.where(u)[0];off=np.where(~v&np.roll(v,1))[0];Z.append(sorted(((T[o]+T[(off[off>o][0] if (off>o).any() else off[0])]+(0 if (off>o).any() else 2*np.pi))/2)%(2*np.pi) for o in on))
            ref=np.array(Z[0]);X=np.array(Z);dr=np.mean([min(np.abs(np.angle(np.exp(1j*(np.roll(z,s)-ref)))).mean() for s in range(len(z))) for z in X])
            s=(c0[1],-dr)
            if best is None or s>best[0]: best=(s,c0[0],dr,ref,(hx,hy))
    if best is None: return None
    return dict(n=best[1],agree=best[0][0],drift=float(best[2]),fields=len(F),iou=float(iou),asp=min(w,hh)/max(w,hh),ang=[float(z) for z in best[3]],small=float(min(sb[j,4] for j in F)/max(sb[j,4] for j in F)),ink=float(a.sum()/f.sum()))
if __name__=="__main__" and len(sys.argv)>1:
    im=np.zeros((512,512),np.uint8);cv2.circle(im,(256,256),240,1,14)
    for n in (2,3,4,5,6,7,8,12):
        j=im.copy()
        for q in range(n): cv2.line(j,(270,245),(int(256+240*np.cos(q*2*np.pi/n+.2)),int(256+240*np.sin(q*2*np.pi/n+.2))),1,12)
        w=wheel(j);print(n,w['n'],w['agree'],round(w['drift'],3),w['fields'])
    d,e=load();also_atlas();T=paths();o=[]
    q=e[(e.ink==0)&(e.node>0)&(e.area>=150)&(e.inr>=3.5)].groupby('id').size();q=q[(q>=2)&(q<=40)]
    print(len(q))
    for i in q.index[int(sys.argv[1])::3]:
        P=[p for s in T[i][1:] for p in polys(s)];w=wheel(raster(P))
        if w: w['id']=i;o.append(w)
    o=pd.DataFrame(o);o.to_parquet('deep/rings/wheels0_'+sys.argv[1]+'.parquet');print(len(o));g=o[(o.agree>=5)&(o.drift<.12)];print(len(g),pd.crosstab(g.n,g.fields))
