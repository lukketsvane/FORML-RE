"""Zhang and Suen's thinning, pixel for pixel what scikit-image gives, but only the rim is looked at in each pass."""
import numpy as np,numba as nb
# what may go in the first pass (1), in the second (2) or in either (3), by the eight neighbours: north-west first, then clockwise
_T=np.array([int(c) for c in
 '0001001300311013000000002020303300000000300000000000000020003022'
 '0000000000000000000000000000000020000000200020003000000030003020'
 '0031001300000001000000000000000131000000000000002000000000000000'
 '2313001300000001000000000000000023010001000000003301000022002000'],np.uint8)
LUT=np.stack([(_T&1)>0,(_T&2)>0]).astype(np.uint8);DY=np.array([-1,-1,-1,0,1,1,1,0]);DX=np.array([-1,0,1,1,1,0,-1,-1])
@nb.njit(cache=True)
def _thin(m,LUT,DY,DX):
    H,W=m.shape;a=np.zeros((H+2,W+2),np.uint8);a[1:-1,1:-1]=m;inl=np.zeros((H+2,W+2),np.uint8);n=0
    Y=np.empty(H*W,np.int32);X=np.empty(H*W,np.int32);RY=np.empty(H*W,np.int32);RX=np.empty(H*W,np.int32)
    for y in range(1,H+1):
        for x in range(1,W+1):
            if a[y,x]:
                for d in range(8):
                    if not a[y+DY[d],x+DX[d]]: Y[n]=y;X[n]=x;n+=1;inl[y,x]=1;break
    while True:
        gone=0
        for q in range(2):
            r=0
            for i in range(n):
                y=Y[i];x=X[i];c=0
                for d in range(8): c|=a[y+DY[d],x+DX[d]]<<d
                if LUT[q,c]: RY[r]=y;RX[r]=x;r+=1
            for i in range(r): a[RY[i],RX[i]]=0
            if r:
                j=0
                for i in range(n):
                    if a[Y[i],X[i]]: Y[j]=Y[i];X[j]=X[i];j+=1
                n=j
                for i in range(r):
                    for d in range(8):
                        y=RY[i]+DY[d];x=RX[i]+DX[d]
                        if a[y,x] and not inl[y,x]: inl[y,x]=1;Y[n]=y;X[n]=x;n+=1
            gone+=r
        if not gone: break
    return a[1:-1,1:-1].copy()
def thin(m): return _thin((m>0).astype(np.uint8),LUT,DY,DX).astype(bool)
if __name__=='__main__':
    # against scikit-image, on real carvings and on noise
    import sys,time,pickle,json;sys.path.insert(0,'work');from skimage.morphology import skeletonize;from geom import polys,raster;from skel2 import body
    X=pickle.load(open('work/paths.pkl','rb'));I=json.load(open('work/ids.json'));r=np.random.default_rng(0);bad=0;t0=t1=0.;thin(np.ones((9,9)))
    for i in r.integers(len(I),size=1200):
        try: m=body(raster([c for s in X[I[i]][1:] for c in polys(s)],512),2)[0]
        except Exception: continue
        t=time.time();a=skeletonize(m.astype(bool));t0+=time.time()-t;t=time.time();b=thin(m);t1+=time.time()-t;bad+=int((a!=b).any())
    import cv2
    for s in range(300):
        f=cv2.GaussianBlur(r.normal(size=(200,200)).astype(np.float32),(0,0),r.uniform(1,9));m=(f>np.quantile(f,r.uniform(.3,.8))).astype(np.uint8);bad+=int((skeletonize(m.astype(bool))!=thin(m)).any())
    print('1 500 pictures,',bad,'thinned otherwise than by scikit-image; seconds',round(t0,1),'against',round(t1,1))
