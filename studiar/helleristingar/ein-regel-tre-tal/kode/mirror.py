"""How like its own mirror image is a silhouette? The best overlap over all mirror lines through the centre, 0 to 1."""
import sys,json,pickle;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from joblib import Parallel,delayed
Z=96;ANG=np.arange(0,180,5.)
def sym(m):
    """m: filled silhouette, any size"""
    c=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];c=max(c,key=cv2.contourArea);f=np.zeros_like(m);cv2.drawContours(f,[c],-1,1,-1);M=cv2.moments(f,True)
    if M['m00']<20: return np.nan
    cx,cy=M['m10']/M['m00'],M['m01']/M['m00'];r=np.sqrt(((c[:,0]-[cx,cy])**2).sum(1).max());s=(Z/2-2)/r;b=0.
    A=np.float32([[s,0,Z/2-s*cx],[0,s,Z/2-s*cy]]);g=cv2.warpAffine(f*255,A,(Z,Z),flags=cv2.INTER_AREA)>127
    for a in ANG:
        t=np.deg2rad(2*a);R=np.float32([[np.cos(t),np.sin(t),0],[np.sin(t),-np.cos(t),0]]);R[:,2]=np.array([Z/2,Z/2])-R[:,:2]@np.array([Z/2,Z/2]);h=cv2.warpAffine(g.astype(np.uint8)*255,R,(Z,Z),flags=cv2.INTER_LINEAR)>127
        # small shifts, since the centre of an uneven outline is a little off
        for d in (-2,0,2):
            q=np.roll(h,(int(round(d*np.cos(np.deg2rad(a)))),int(round(-d*np.sin(np.deg2rad(a))))),(0,1));b=max(b,(g&q).sum()/(g|q).sum())
    return float(b)
if __name__=='__main__':
    what=sys.argv[1]
    if what=='signs':
        from signs import *
        T=pd.concat([pd.read_parquet(f'work/s_{s}.parquet') for s in SETS],ignore_index=True);T=T[(T.share>=.8)&T.k_t33.between(4,16)];S={s:dict(SETS[s]()) for s in SETS}
        from skel2 import body
        T['sym']=Parallel(4,batch_size=20)(delayed(lambda v:sym(body(mask(v),2)[0]))(S[s][n]) for s,n in zip(T.set,T.name));T.to_parquet('work/signs_sym.parquet');print(len(T),T.groupby('set').sym.median())
    else:
        import pandas as pd
        from geom import polys,raster;from skel2 import body;from base import usable
        X=pickle.load(open('work/paths.pkl','rb'));D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(4,16)]
        def one(i):
            try: return sym(body(raster([c for s in X[i][1:] for c in polys(s)],256),1)[0])
            except Exception: return np.nan
        v=Parallel(4,batch_size=200)(delayed(one)(i) for i in E.id) if False else None
        ids=list(E.id);J=[[ids[j] for j in range(a,len(ids),16)] for a in range(16)]
        sub=[[ (i,X[i]) for i in q] for q in J];del X
        def many(q):
            o=[]
            for i,x in q:
                try: o.append((i,sym(body(raster([c for s in x[1:] for c in polys(s)],256),1)[0])))
                except Exception: o.append((i,np.nan))
            return o
        R=sum(Parallel(4)(delayed(many)(q) for q in sub),[]);pd.DataFrame(R,columns=['id','sym']).to_parquet('work/rock_sym.parquet');print(len(R))
