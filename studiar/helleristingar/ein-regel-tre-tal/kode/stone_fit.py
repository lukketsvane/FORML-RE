"""Where on the older figure did later hands put new limbs, and did they copy? A new limb obeys the same limb rule as everywhere else."""
import sys;sys.path.insert(0,'work')
from stone import *
from cubic import cubic
TAU=.033
def edges(t): return [(i,u,v,L,P) for i,(u,v,L,P) in t.E.items()]
def one(i,r):
    o,n,cm=pair(r);to,fo=tree(o);ys,xs=np.nonzero(n);S=max(np.ptp(ys),np.ptp(xs));tol=max(2,int(round(.4/cm)))
    ks=[u for u in to.inc if to.inc[u]];N_=np.array([[u,*to.N[u]] for u in ks]);E_=[(e[0],e[1],e[2]) for e in to.E.values()];A,_=cubic(N_,E_,np.random.default_rng(i));k=sum(len(v)==1 for v in A.values())
    d=((n==1)&(cv2.dilate(o,EL(tol))==0)).astype(np.uint8);c,l,st,_=cv2.connectedComponentsWithStats(d,connectivity=8);out=[]
    for j in range(1,c):
        q=(l==j).astype(np.uint8);a=q.sum()*cm*cm
        if a<1.5: continue
        g=cv2.dilate(q,EL(tol+3));touch=g&o
        if not touch.any(): out.append(dict(i=i,j=j,kind='apart',area=a));continue
        # protrusion beyond the older figure and breadth of the new part
        dist=cv2.distanceTransform(1-o,cv2.DIST_L2,5);p=dist[q==1].max();w=2*np.percentile(cv2.distanceTransform(q,cv2.DIST_L2,5)[q==1],95)
        yy,xx=np.nonzero(touch);z=np.array([xx.mean(),yy.mean()])
        tips=[(np.hypot(*(z-to.N[u][:2]))-to.N[u][2],u) for u in ks if to.deg(u)==1];dt=min(tips)[0]
        near=min((float((np.hypot(P[:,0]-z[0],P[:,1]-z[1])-P[:,2]).min()),(to.deg(u)>1 and to.deg(v)>1)) for _,u,v,L,P in edges(to))
        limb=p>=TAU*S and p>=w
        out.append(dict(i=i,j=j,kind='tip' if dt<.6*w else 'side',limb=bool(limb),inner=bool(near[1]),p=p*cm,w=w*cm,area=a,k=k,x=z[0],y=z[1]))
    return out,k
if __name__=='__main__':
    T=[];K={}
    for i,r in enumerate(R): o,k=one(i,r);T+=o;K[i]=k
    for t in T:
        if t['kind']!='apart': print(t['i'],t['kind'],'LIMB' if t['limb'] else 'small','inner' if t['inner'] else 'outer','p %.1f w %.1f cm'%(t['p'],t['w']),'k',t['k'])
