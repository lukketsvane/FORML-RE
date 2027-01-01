"""a carving as one clean shape: exact outline, pixel steps taken away, y up, longest side 1, centred"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode',S+'work']
import numpy as np,cv2
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
import pandas as pd
from read2 import mask
from draw import outline
_id=None
def fid(i):
    global _id
    if _id is None: _id=pd.read_parquet(S+'work/D.parquet',columns=['id']).id
    return _id[i]
def shape(i,sig=1.6,keep=.002,N=2400):
    """sig in steps of the tracing's own pixel; N is the working size"""
    P=outline(fid(i));L=[np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in P];e=np.vstack(L);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k]
    flat=(e.min(1)<1e-3*l);st=flat.any() and l[flat].sum()/l.sum()>.4
    px=np.percentile(l[flat],10) if st else 1/256
    M=np.zeros((N,N),np.uint8);s=N*.92
    cv2.fillPoly(M,[np.round((np.c_[p[:,0],-p[:,1]]*s+N/2)*16).astype(np.int32) for p in P],255,cv2.LINE_AA,4)
    g=cv2.GaussianBlur(M,(0,0),max(1.,sig*px*s))
    C,H=cv2.findContours((g>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    out=[];hol=[]
    for c,h in zip(C,H[0]):
        if len(c)<20: continue
        q=c[:,0].astype(float);n=len(q);w=np.exp(-.5*(np.arange(-12,13)/5.)**2);w/=w.sum()
        q=np.c_[[np.convolve(np.r_[q[-12:,j],q[:,j],q[:12,j]],w,'valid') for j in (0,1)]].T
        q=(q-N/2)/s*[1,-1];p=Polygon(q).buffer(0)
        (hol if h[3]>=0 else out).append(p)
    S=unary_union(out)
    if hol: S=S.difference(unary_union(hol))
    G=[p for p in getattr(S,'geoms',[S]) if p.area>keep*S.area]
    return MultiPolygon(G) if len(G)>1 else G[0],px,st
def tomask(i):
    """map from the reading's coordinates (256 mask, y down) to the shape's"""
    m=mask(i);y,x=np.nonzero(m);P=np.vstack(outline(fid(i)));a=P.min(0);b=P.max(0)
    x0,x1,y0,y1=x.min(),x.max()+1,y.min(),y.max()+1;k=(b-a).max()/max(x1-x0,y1-y0)
    return lambda q:np.c_[(np.asarray(q,float)[...,0]+.5-(x0+x1)/2)*k+(a[0]+b[0])/2,-((np.asarray(q,float)[...,1]+.5-(y0+y1)/2)*k)+(a[1]+b[1])/2]
