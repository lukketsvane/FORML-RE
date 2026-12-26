"""All against all. near.py <half> -> deep/twins/near<h>.npz : for each figure the best on every continent (up to 6 each), other source, other rock; sim = correlation of the blurred pictures, as it stands or mirrored"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/twins')
import numpy as np,pandas as pd,cv2;cv2.setNumThreads(1)
C=['Europe','Asia','Africa','Oceania','N America','S America']
MISS={'kanozero-kamennyi7':(67.05,34.15),'kola-kanozero-chalmn':(67.05,34.15)};MC=dict(AU=(-25,134),US=(37,-114),VE=(6,-66),BR=(-5,-60),GY=(5,-59),SE=(60,15),BS=(24,-76),GB=(54,-3),CL=(-27,-70),FR=(46,2),LS=(-29.5,28.3),PE=(-12,-76),EG=(23,33),PT=(40,-8),DK=(55.5,10),ZA=(-29,26))
def geo(d):
    d=d.copy();d['land']=d.land.fillna('Europe')
    for s,(a,b) in MISS.items(): m=(d.source==s)&d.lat.isna();d.loc[m,'lat']=a;d.loc[m,'lon']=b
    for s,(a,b) in MC.items(): m=(d.country==s)&d.lat.isna();d.loc[m,'lat']=a;d.loc[m,'lon']=b
    return d
def feat(M,flip=False,s=1.6):
    X=np.empty((len(M),1024),np.float32)
    for i,m in enumerate(M):
        a=cv2.GaussianBlur(m.astype(np.float32)[:,::-1] if flip else m.astype(np.float32),(0,0),s);X[i]=cv2.resize(a.copy(),(32,32),interpolation=cv2.INTER_AREA).ravel()
    X-=X.mean(1,keepdims=True);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;return X
def xyz(d): a=np.radians(d.lat.values.astype(float));b=np.radians(d.lon.values.astype(float));return np.c_[np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)].astype(np.float32)
def km(U,V): return 6371*np.arccos(np.clip((U*V).sum(-1),-1,1))
if __name__=='__main__':
    h=sys.argv[1];assert h=='0';d=geo(pd.read_parquet(f'deep/twins/d{h}.parquet'));M=np.load(f'deep/twins/m{h}.npy');print(d.lat.isna().sum(),d.land.value_counts().to_dict())
    X=feat(M);Y=feat(M,True);c=d.land.map({c:i for i,c in enumerate(C)}).values;src=pd.factorize(d.source)[0];rk=pd.factorize(d.rock)[0];N=len(d);K=6
    idx=[np.where(c==j)[0] for j in range(6)];J=np.zeros((N,6,K),np.int32);V=np.zeros((N,6,K),np.float32);B=1000
    for a in range(0,N,B):
        s=np.maximum(X[a:a+B]@X.T,X[a:a+B]@Y.T);s[src[a:a+B,None]==src[None]]=-1;s[rk[a:a+B,None]==rk[None]]=-1
        for j in range(6):
            t=s[:,idx[j]];o=np.argpartition(-t,K,1)[:,:K];v=np.take_along_axis(t,o,1);q=np.argsort(-v,1);J[a:a+B,j]=idx[j][np.take_along_axis(o,q,1)];V[a:a+B,j]=np.take_along_axis(v,q,1)
    np.savez(f'deep/twins/near{h}.npz',J=J,V=V);d.to_parquet(f'deep/twins/d{h}.parquet')
