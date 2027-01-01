"""The same open reading for everything that is not a rock figure: animals and plants, chairs, noise, finished sketches."""
import sys,json,glob,os,pickle;sys.path.insert(0,'work')
from base import *;from core import code;from final import TAU
from joblib import Parallel,delayed
def three(N,E): return code(N,E,1.),code(N,E,1.5),code(N,E,2.)
def chair(f):
    from chairs import silhouette;from final import measure
    r=silhouette(f)
    if r is None or r[1]<.8 or r[2]>.02: return None
    m=measure(r[0],lims=False)['m'][.033];return (os.path.basename(f)[7:-7],m['k'])+three(m['N'],m['E'])
if __name__=='__main__':
    for f in ('o_organisms','o_sketch','o_fresh1','o_random'):
        R=pickle.load(open(f'work/{f}.pkl','rb'));T=pd.read_parquet(f'work/{f}.parquet');assert len(R)==len(T);c=[three(r['m'][TAU]['N'],r['m'][TAU]['E']) for r in R]
        for i,n in enumerate(('c1.0','c1.5','c2.0')): T[n]=[x[i] for x in c]
        T=T.rename(columns={'k':'k_t33','cub':'cub_t33'});T.to_parquet(f'work/{f}_open.parquet');print(f,len(T),flush=True)
    from chairs import SRC
    F=sorted(glob.glob(SRC+'/*.png'));C=pd.DataFrame([x for x in Parallel(2,batch_size=20)(delayed(chair)(f) for f in F) if x],columns=['id','k_t33','c1.0','c1.5','c2.0']);O=pd.read_parquet('work/o_chairs.parquet');C=C.merge(O[['id','cub_t33','k_t33']].rename(columns={'k_t33':'kk'}),on='id');assert (C.k_t33==C.kk).all();C.to_parquet('work/o_chairs_open.parquet');print('chairs',len(C))
