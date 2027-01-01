"""Which clear figures stand twice? Every outline is laid level and brought to one size, and all pairs that cover each other by .80 or more are written down. twice2.py looks at them again, and closer"""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,cv2
from joblib import Parallel,delayed
from draw import outline
W=64
def ras(P,a):
    U=np.vstack(P);c,s=np.cos(a),np.sin(a);R=np.array([[c,-s],[s,c]]);V=[p@R.T for p in P];U=np.vstack(V);lo,hi=U.min(0),U.max(0);k=(4*W-16)/max(hi-lo);im=np.zeros((4*W,4*W),np.uint8)
    cv2.fillPoly(im,[np.round((p-(lo+hi)/2)*k+2*W).astype(np.int32) for p in V],255);im=cv2.GaussianBlur(cv2.resize(im,(W,W),interpolation=cv2.INTER_AREA),(0,0),1.2).astype(np.float32).ravel();im-=im.mean();return im/(np.linalg.norm(im)+1e-9)
def one(i):
    P=outline(i);m=np.zeros((256,256),np.uint8);U=np.vstack(P);lo,hi=U.min(0),U.max(0);cv2.fillPoly(m,[np.round((p-lo)*240/max(hi-lo)+8).astype(np.int32) for p in P],1);y,x=np.nonzero(m);x=x-x.mean();y=y-y.mean();a=.5*np.arctan2(2*(x*y).mean(),(x*x).mean()-(y*y).mean());return ras(P,0),ras(P,-a),ras(P,np.pi-a)
if __name__=='__main__':
    Q=pd.read_pickle('v11/Q.pkl').reset_index(drop=True)
    O=Parallel(4,batch_size=64)(delayed(one)(i) for i in Q.id);A,B,C=(np.array([o[j] for o in O]) for j in range(3));S=np.maximum(np.maximum(A@A.T,B@B.T),B@C.T);np.fill_diagonal(S,0);S=np.triu(S)
    a,b=np.nonzero(S>.80);o=np.argsort(-S[a,b]);T=pd.DataFrame(dict(a=Q.id[a[o]].values,b=Q.id[b[o]].values,like=S[a,b][o].round(3),ka=Q.k[a[o]].values,kb=Q.k[b[o]].values,ma=Q.mclass[a[o]].values,mb=Q.mclass[b[o]].values,sa=Q.by[a[o]].values,sb=Q.by[b[o]].values));T.to_csv('g12/twice_all.csv',index=False);print(len(T),'pairs that cover each other by .80 or more;',(T.like>.9).sum(),'by .90')
