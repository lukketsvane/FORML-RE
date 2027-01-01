"""Reads the figures of the atlas that the collection of vectors lacks, in the same way (final.py, load.py), from the atlas's own outlines. Writes work/o_atlas.parquet and work/o_atlas_limbs.parquet"""
import sys,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from final import measure,SIZE,TAU
from geom import polys,raster
from core import code
from cubic import reading
from limbs import rows,COL
from joblib import Parallel,delayed
A='/home/user/petroglyf.iverfinne.no/website/atlas/'
def one(j,path):
    try:
        Q=polys(path);r=measure(raster(Q,SIZE));m=r['m'][TAU];r['i']=j;d={k:r[k] for k in('share','parts','holes','ink','area','hull','per','rough','flat')};d.update(j=j,maxr=r.get('maxr',np.nan),len=r.get('len',np.nan),axis=r.get('axis',np.nan),w=r['box'][0],h=r['box'][1],k_t33=m['k'])
        d['cub_t33'],d['forks_t33'],d['axes_t33'],d['split_t33']=reading(m['N'],m['E'],np.random.default_rng(j))
        for l in (1.,1.5,2.): d[f'c{l}']=code(m['N'],m['E'],l)
        return d,rows(r,j)
    except Exception as e: return dict(j=j,err=repr(e)),[]
if __name__=='__main__':
    F=json.load(open(A+'figures.json'));T=[t for j in range(29) for t in json.load(open(A+f'thumbs-{j}.json'))];have=set(pd.read_parquet('work/D.parquet',columns=['id']).id);J=[j for j,r in enumerate(F['rows']) if r[17] not in have]
    R=Parallel(int(sys.argv[1]) if len(sys.argv)>1 else 4,batch_size=32)(delayed(one)(j,T[j]) for j in J);d=pd.DataFrame([r[0] for r in R]);f=F['fields'];g=lambda j,n,L=None:(F[L][F['rows'][j][f.index(n)]] if L else F['rows'][j][f.index(n)])
    d['id']=[g(j,'id') for j in d.j];d['site']=[g(j,'site') for j in d.j];d['country']=[g(j,'country','countries') for j in d.j];d['region']=[g(j,'region','regions') for j in d.j];d['mclass']=[g(j,'motif_class','motif_classes') for j in d.j];d['media_type']=[g(j,'media_type','media_types') for j in d.j];d['lat']=[g(j,'lat') for j in d.j];d['lon']=[g(j,'lon') for j in d.j]
    d.to_parquet('work/o_atlas.parquet');L=pd.DataFrame(sum([r[1] for r in R],[]),columns=COL);L.to_parquet('work/o_atlas_limbs.parquet');print(len(d),'read;',d.get('err',pd.Series(dtype=object)).notna().sum(),'failed;',len(L),'limbs');print(d.k_t33.value_counts().sort_index().head(16).to_dict());print(d.mclass.value_counts().head(12).to_dict())
