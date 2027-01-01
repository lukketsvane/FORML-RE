"""reads the nesting of ink and fields: every figure of one half -> rows (id,node,parent,ink,area,inr,x,y,w,h). Node 0 is the ground outside. Raster longest side 496 of 512."""
import sys;sys.path.insert(0,'work')
import numpy as np,cv2
from geom import polys
SZ=512
def raster(P):
    lo=np.min([p.min(0) for p in P],0);hi=np.max([p.max(0) for p in P],0);w=hi-lo
    if w.max()<=0: return None
    s=(SZ-16)/w.max();o=(SZ-w*s)/2;q=[np.round(((p-lo)*s+o)*16).astype(np.int32) for p in P];im=np.zeros((SZ,SZ),np.uint8);cv2.fillPoly(im,q,1,shift=4);return im
def nest(im,minink=60,minfield=60):
    """nodes: list of dict; drops specks of ink and pinholes below min px"""
    # drop small first: pinholes filled, specks removed
    n,L,st,_=cv2.connectedComponentsWithStats(1-im,connectivity=4)
    im=im.copy();k=st[:,4]<minfield;k[0]=False
    if k.any(): im[k[L]]=1
    n,L,st,_=cv2.connectedComponentsWithStats(im,connectivity=8);k=st[:,4]<minink;k[0]=False
    if k.any(): im[k[L]]=0
    na,A,sa,ca=cv2.connectedComponentsWithStats(im,connectivity=8);nb,B,sb,cb=cv2.connectedComponentsWithStats(1-im,connectivity=4)
    da=cv2.distanceTransform(cv2.copyMakeBorder(im,1,1,1,1,cv2.BORDER_CONSTANT,value=0),cv2.DIST_L2,5)[1:-1,1:-1];db=cv2.distanceTransform(1-im,cv2.DIST_L2,5)
    out=[];ground=B[0,0];ida={};idb={ground:0};out.append([0,-1,0,int(sb[ground,4]),0.,0,0,0,0])
    # outer contour (parent -1) of piece a: pixel left of its leftmost pixel is the ground it stands in; hole contour gives field
    par={}
    for a in range(1,na):
        x,y,w,h=sa[a,:4];r=np.where(A[y:y+h,x]==a)[0][0]+y;par[('a',a)]=('b',B[r,x-1])
    for b in range(1,nb):
        if b==ground: continue
        x,y,w,h=sb[b,:4];r=np.where(B[y:y+h,x]==b)[0][0]+y;par[('b',b)]=('a',A[r,x-1])
    ids={('b',ground):0}
    for t in par: ids[t]=len(ids)
    peak=lambda M,L,q: float((M[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]*(L[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]==q[5])).max())
    for t,p in par.items():
        s=(sa if t[0]=='a' else sb)[t[1]];m=peak(da if t[0]=='a' else db,A if t[0]=='a' else B,[*s,t[1]]);out.append([ids[t],ids[p],int(t[0]=='a'),int(s[4]),float(m),int(s[0]),int(s[1]),int(s[2]),int(s[3])])
    return out,im
if __name__=='__main__':
    import pandas as pd
    from deep import everything,also_atlas,paths
    HALF=int(sys.argv[1]);assert HALF==0
    d=everything();d=d[d.ok&(d.half2==HALF)&~(d.holes==0)];m=int(sys.argv[2]);d=d.iloc[m::3];also_atlas();T=paths();o=[]
    cv2.setNumThreads(1)
    for i in d.id:
        P=[p for s in T[i][1:] for p in polys(s)]
        if not P: continue
        im=raster(P)
        if im is None: continue
        n,_=nest(im);o+=[(i,*r) for r in n]
    e=pd.DataFrame(o,columns=['id','node','par','ink','area','inr','x','y','w','h']);e.to_parquet(f'deep/rings/nest0_{m}.parquet');print(len(e),e.id.nunique())
