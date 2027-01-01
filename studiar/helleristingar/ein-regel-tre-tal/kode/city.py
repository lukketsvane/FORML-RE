"""Buildings seen from above, read as the carvings are. usage: city.py <processes> <city> ... ; takes city/pbf/<city>.osm.pbf, writes city/read/<city>.pkl"""
import sys,os,pickle;sys.path.insert(0,'work')
import numpy as np,cv2,osmium
KEYS=('building','amenity','historic','tourism','start_date','building:levels','building:use','building:part','religion','man_made','aeroway','railway','office','shop','leisure','healthcare','military','name','roof:shape','height')
def rings(path,n):
    """every building outline that has enough corners, with its tags: the outer ring of its largest part, in metres"""
    F=osmium.filter.KeyFilter('building')
    for a in osmium.FileProcessor(path).with_areas(F).with_filter(F):
        if not a.is_area(): continue
        b=a.tags.get('building');n[b]=n.get(b,0)+1;R=list(a.outer_rings())
        if max(map(len,R),default=0)<10: continue
        P=[]
        for r in R:
            q=np.array([(x.lon,x.lat) for x in r if x.location.valid()])
            if len(q)>3: o=q[0].copy();q=(q-o)*[111320*np.cos(np.radians(o[1])),110570];P.append((q[:-1],abs(.5*np.sum(q[:-1,0]*np.roll(q[:-1,1],-1)-np.roll(q[:-1,0],-1)*q[:-1,1])),tuple(o)))
        if P: Q=max(P,key=lambda p:p[1]);yield (('w' if a.from_way() else 'r')+str(a.orig_id()),{x.k:x.v for x in a.tags if x.k in KEYS},Q[0],Q[1],Q[1]/sum(p[1] for p in P),Q[2],sum(1 for r in R for _ in a.inner_rings(r)))
import skel2;from thin import thin;skel2.skeletonize=thin          # the same thinning, faster
from skel2 import Tree,body;from final import SIZE,S,TAU;from cubic import reading;from core import code
def candidate(q):
    """could this outline have six limbs? five inward corners that matter, and an outline well inside its hull; else it is not drawn at all"""
    if len(q)<10: return False
    L=np.ptp(q,0).max();h=cv2.convexHull(q.astype(np.float32));ha=cv2.contourArea(h);p=cv2.approxPolyDP(q.astype(np.float32)[:,None],.008*L,True)[:,0].astype(float)
    if ha<=0 or len(p)<9: return False
    a=np.roll(p,1,0)-p;b=np.roll(p,-1,0)-p;c=a[:,0]*b[:,1]-a[:,1]*b[:,0];ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]);inward=((c*np.sign(ar))>0)&(np.abs(c)>1e-9)
    return inward.sum()>=5 and abs(ar)/2<=.86*ha
def draw(q):
    lo=q.min(0);w=np.ptp(q,0).max();P=(q-lo)/w*S;P[:,1]=np.ptp(P[:,1])-P[:,1]+P[:,1].min();P+=(SIZE-np.ptp(P,0))/2-P.min(0);im=np.zeros((SIZE,SIZE),np.uint8);cv2.fillPoly(im,[np.round(P*16).astype(np.int32)],1,cv2.LINE_8,4);return im
def read(q,seed=0):
    f,m,share,*_=body(draw(q),2);t=Tree(f);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];k=sum(t.deg(u)==1 for u in ks)
    if k<4: return dict(k=k,cub='.',c10='.',c15='.')
    N=np.array([[u,*t.N[u]] for u in ks],np.float32);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],np.float32);return dict(k=k,cub=reading(N,E,np.random.default_rng(seed))[0],c10=code(N,E,1.),c15=code(N,E,1.5))
def city(c):
    import time;t=time.time();n={};R=[];bad=0
    for x in rings(f'city/pbf/{c}.osm.pbf',n):
        if x[3]<60 or not candidate(x[2]): continue
        try: r=read(x[2])
        except Exception: bad+=1;continue
        if r['k']>=4: R.append(dict(id=x[0],tags=x[1],xy=np.round(x[2],1).astype(np.float32),area=x[3],largest=x[4],at=x[5],holes=x[6],**r))
    pickle.dump(dict(city=c,all=n,read=R),open(f'city/read/{c}.part','wb'));os.rename(f'city/read/{c}.part',f'city/read/{c}.pkl');k=np.array([r['k'] for r in R]);return f"{c} buildings {sum(n.values())} four limbs or more {len(R)} six to twelve {int(((k>=6)&(k<=12)).sum())} clear {sum(6<=r['k']<=12 and r['c10']==r['cub'] for r in R)} errors {bad} {time.time()-t:.0f} s"
if __name__=='__main__':
    from joblib import Parallel,delayed
    os.makedirs('city/read',exist_ok=True);C=[c for c in sys.argv[2:] if not os.path.exists(f'city/read/{c}.pkl')];C.sort(key=lambda c:-os.path.getsize(f'city/pbf/{c}.osm.pbf'))
    for r in Parallel(int(sys.argv[1]),return_as='generator_unordered',batch_size=1)(delayed(city)(c) for c in C): print(r,flush=True)
