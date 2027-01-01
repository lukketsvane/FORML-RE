"""Are there doubles left among the clear figures? Every clear figure as a small picture, stretched to a square; pairs that cover each other almost wholly are the same carving or the same drawing."""
import sys;sys.path.insert(0,'work')
from base import *;from axis import paths,polys,raster
import numpy as np;from joblib import Parallel,delayed
from PIL import Image
D=pd.read_parquet('work/D.parquet').set_index('i');lo=int(sys.argv[1]) if len(sys.argv)>1 else 6
E=D[usable(D)&~D.dup&D.k_t33.between(lo,12)&(D['c1.0']==D.cub_t33)]
def small(fid,n=48):
    m=raster([c for q in paths()[fid][1:] for c in polys(q)],256);m=np.asarray(m)>0;y,x=np.nonzero(m);m=m[y.min():y.max()+1,x.min():x.max()+1];h,w=m.shape
    return np.asarray(Image.fromarray((m*255).astype('uint8')).resize((n,n),Image.BOX),float)/255,w/h
def part(I): return [small(f) for f in I]
ids=E.id.tolist();C=[ids[j::12] for j in range(12)];R=Parallel(3)(delayed(part)(c) for c in C);M=np.zeros((len(ids),48*48),np.float32);A=np.zeros(len(ids))
for j,r in enumerate(R):
    for t,(m,a) in enumerate(r): M[j+12*t]=m.ravel();A[j+12*t]=a
Z=M-M.mean(1,keepdims=True);Z/=np.linalg.norm(Z,axis=1,keepdims=True)+1e-9;F=M[:, :].reshape(-1,48,48)[:,:,::-1].reshape(len(ids),-1);Y=F-F.mean(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9
out=[]
for name,W in (('as it stands',Z),('turned over',Y)):
    for s in range(0,len(ids),1000):
        S=Z[s:s+1000]@W.T
        for a,b in zip(*np.nonzero(S>.80)):
            a+=s
            if a<b and abs(np.log(A[a]/A[b]))<.12: out.append((float(S[a-s,b]),name,E.index[a],E.index[b]))
o=pd.DataFrame(out,columns=['r','how','a','b']);o['sa']=E.source.reindex(o.a).values;o['sb']=E.source.reindex(o.b).values;o['ka']=E.k_t33.reindex(o.a).values;o['kb']=E.k_t33.reindex(o.b).values;o['ca']=E.country.reindex(o.a).values;o['cb']=E.country.reindex(o.b).values;o.to_pickle('work/doubles.pkl')
print(len(E),'clear; pairs over .80:',len(o));
for t in (.95,.9,.85,.8): z=o[o.r>t];print(t,len(z),'same country',int((z.ca==z.cb).sum()),'other source, same country',int(((z.ca==z.cb)&(z.sa!=z.sb)).sum()),'| turned over',int((z.how=='turned over').sum()))
print(o[(o.r>.85)&(o.ca==o.cb)].groupby(['sa','sb']).size().sort_values(ascending=False).head(25).to_string())
