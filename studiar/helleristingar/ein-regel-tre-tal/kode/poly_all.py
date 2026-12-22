import pickle,numpy as np,sys
sys.path.insert(0,'work');from geom import *
from joblib import Parallel,delayed
P=pickle.load(open('work/paths.pkl','rb'));K=list(P)
def f(k):
    try:
        q=polys(P[k][1]);im=raster(q,256) if q else None
        return k,(np.packbits(im) if im is not None else None),len(q),sum(map(len,q))
    except Exception as e: return k,None,-1,str(e)
R=Parallel(4,batch_size=200)(delayed(f)(k) for k in K)
bad=[r for r in R if r[1] is None];print('bad',len(bad),bad[:5])
ids=[r[0] for r in R if r[1] is not None]
M=np.stack([r[1] for r in R if r[1] is not None]);np.save('work/mask256.npy',M)
import json;json.dump(ids,open('work/ids.json','w'));print(M.shape,M.nbytes/1e6,'MB')
