"""Second look at the pairs of twice.py. Both outlines are brought to one frame of 240 dots, as they stand on the rock and laid level, and moved by a few dots. How far does the one lie from the other, at every point of its edge? The likeliest come first, measured against the breadth of the figure. 450 of them were drawn side by side and judged by eye, and g12/twice_yes.csv holds the ones that are one carving"""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,cv2
from joblib import Parallel,delayed
from draw import outline
T=pd.read_csv('g12/twice_all.csv');D=pd.read_parquet('work/D.parquet',columns=['id','country']).set_index('id');T['ca']=D.country.reindex(T.a).values;T['cb']=D.country.reindex(T.b).values;T=T[(T.ca==T.cb)|T.ca.isna()|T.cb.isna()].reset_index(drop=True)
def frame(P,a):
    c,s=np.cos(a),np.sin(a);V=[p@np.array([[c,-s],[s,c]]).T for p in P];U=np.vstack(V);lo,hi=U.min(0),U.max(0);k=240/max(hi-lo);m=np.zeros((300,300),np.uint8);cv2.fillPoly(m,[np.round((p-(lo+hi)/2)*k+150).astype(np.int32) for p in V],1)
    e=cv2.morphologyEx(m,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8));y,x=np.nonzero(e);j=np.random.default_rng(0).choice(len(x),min(900,len(x)),replace=False);return np.c_[x[j],y[j]],np.minimum(cv2.distanceTransform(1-e,cv2.DIST_L2,3),15).astype(np.float32),m
def three(i):
    P=outline(i);y,x=np.nonzero(frame(P,0)[2]);c=np.cov(np.c_[x,y].T.astype(float));a=.5*np.arctan2(2*c[0,1],c[0,0]-c[1,1]);return [frame(P,0)[:2],frame(P,-a)[:2],frame(P,np.pi-a)[:2]]
I=sorted(set(T.a)|set(T.b));F=dict(zip(I,Parallel(4,batch_size=32)(delayed(three)(i) for i in I)));S=[(u,v) for u in (-4,-2,0,2,4) for v in (-4,-2,0,2,4)]
def far(X,d,s): Y=X+np.array(s);Y=np.clip(Y,0,299);return d[Y[:,1],Y[:,0]].mean()
def pair(a,b): return min(max(far(A[0],B[1],s),far(B[0],A[1],(-s[0],-s[1]))) for A,B in ((F[a][0],F[b][0]),(F[a][1],F[b][1]),(F[a][1],F[b][2])) for s in S)
T['off']=[pair(a,b) for a,b in zip(T.a,T.b)];C={}
def broad(i):
    if i not in C: U=np.vstack(outline(i));U=U-U.mean(0);V=U@np.linalg.eigh(np.cov(U.T))[1];C[i]=np.ptp(V[:,0])/np.ptp(V[:,1])
    return C[i]
T['rel']=[f/240/min(broad(a),broad(b)) for f,a,b in zip(T.off,T.a,T.b)];T.sort_values('rel').to_csv('g12/twice_near.csv',index=False);print(len(T),'pairs from one country')
