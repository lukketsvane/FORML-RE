"""A walk through real carvings, each hardly different from the last: from a ship by way of a goat to a person. A step may add or take one limb at most, and may not change the figure's proportion much."""
import sys;sys.path.insert(0,'deep/twins')
from likeness import *
import json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
d=pd.read_parquet('deep/twins/D0.parquet');M=np.load('deep/twins/M0.npy')
q=np.where(d.solid&(d.share>=.995)&(d.rough<1.09)&(d.ink/d.area>=.99)&(d.per/np.sqrt(d.area)>9)&~d.mclass.isin(['stupa','scene_composite']))[0];e=d.iloc[q].reset_index(drop=True);print(len(e));e.to_parquet('deep/twins/W0.parquet')
X=feat(M[q]);Y=feat(M[q][:,:,::-1]);N=len(e);k=e.k.values.astype(float);w_,h_=e.w.values.astype(float),e.h.values.astype(float);r=np.where(w_>h_,2-h_/w_,w_/h_);rk=pd.factorize(e.rock)[0]
I=[];J=[];V=[];F=[];B=1000;KN=25
for a in range(0,N,B):
    s0=X[a:a+B]@X.T;s1=X[a:a+B]@Y.T;f=s1>s0+.01;s=np.where(f,s1,s0);s[np.abs(k[a:a+B,None]-k[None])>1]=-1;s[np.abs(r[a:a+B,None]-r[None])>.16]=-1;s[rk[a:a+B,None]==rk[None]]=-1
    o=np.argpartition(-s,KN,1)[:,:KN];v=np.take_along_axis(s,o,1);g=np.take_along_axis(f,o,1);i=np.repeat(np.arange(a,min(a+B,N)),KN);w=v.ravel()>.6;I.append(i[w]);J.append(o.ravel()[w]);V.append(v.ravel()[w]);F.append(g.ravel()[w])
I,J,V,F=map(np.concatenate,(I,J,V,F));np.savez('deep/twins/graph0.npz',I=I,J=J,V=V,F=F);print(len(I),np.quantile(V,[.05,.5,.95]))
