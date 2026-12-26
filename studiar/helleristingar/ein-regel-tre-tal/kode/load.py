"""Final table: one row per figure, codes at several joint tolerances, quality flags, duplicate clusters, source, split."""
import sys,pickle,json,re,hashlib;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from core import code
from cubic import reading
from joblib import Parallel,delayed
TAUS=(.02,.033,.05,.075);LAM=(1.,1.5,2.)
def part(a):
    R=pickle.load(open(f'work/g/{a}.pkl','rb'));o=[]
    for r in R:
        if 'err' in r: o.append(dict(i=r['i'],err=r['err']));continue
        d={k:r[k] for k in('i','share','parts','holes','ink','area','hull','per','rough','flat','hv','step','nseg')};d['maxr']=r.get('maxr',np.nan);d['len']=r.get('len',np.nan);d['axis']=r.get('axis',np.nan);d['w'],d['h']=r['box']
        for t in TAUS:
            m=r['m'][t];s=f't{int(t*1000)}';d['k_'+s]=m['k'];d['cub_'+s],d['forks_'+s],d['axes_'+s],d['split_'+s]=reading(m['N'],m['E'],np.random.default_rng(r['i']))
            if t==.033:
                for l in LAM: d[f'c{l}']=code(m['N'],m['E'],l)
        o.append(d)
    return pd.DataFrame(o)
def main():
    F=pd.concat(Parallel(4)(delayed(part)(a) for a in range(4))).sort_values('i').reset_index(drop=True)
    ids=json.load(open('work/ids.json'));m=pd.read_parquet('work/meta.parquet').set_index('id').loc[ids].reset_index();a=pd.read_parquet('work/arch.parquet');D=pd.concat([m,F],axis=1).merge(a,on='id',how='left')
    par={}
    def root(x):
        while par.setdefault(x,x)!=x: par[x]=par[par[x]];x=par[x]
        return x
    for q in json.load(open('/home/user/petroglyf.iverfinne.no/database/research/results/vector-similarity-v4/near_duplicates.json')): par[root(q['id_a'])]=root(q['id_b'])
    P=pd.read_csv('/home/user/FORML-RE/studiar/helleristingar/utforskingar/hender/dobbeltregistreringar.csv')
    for x,y in zip(P.figur_a,P.figur_b): par[root(x)]=root(y)
    D['cl']=[root(x) if x in par else x for x in D.id];D['dup']=D.duplicated('cl')
    D['source']=np.where(D.group=='figures','archive:'+D.archive.fillna('?').astype(str),D.group.str.replace(r'-wave\d+$','',regex=True))
    D['half']=[int(hashlib.sha256(f'limbs-2026|{s}|{t}'.encode()).hexdigest(),16)%2 for s,t in zip(D.source,D.site)]
    C={'SE':'Europe','NO':'Europe','DK':'Europe','FI':'Europe','IT':'Europe','FR':'Europe','ES':'Europe','PT':'Europe','IE':'Europe','GB':'Europe','CH':'Europe','AT':'Europe','BG':'Europe','UA':'Europe','AU':'Oceania','VU':'Oceania','NC':'Oceania','PF':'Oceania','NZ':'Oceania','US':'N America','CA':'N America','MX':'N America','NA':'Africa','ZA':'Africa','EG':'Africa','MA':'Africa','DZ':'Africa','LY':'Africa','NE':'Africa','TD':'Africa','SD':'Africa','PE':'S America','CL':'S America','BR':'S America','AR':'S America','BO':'S America','CO':'S America','VE':'S America','GY':'S America','BS':'N America','GD':'N America','GP':'N America','VC':'N America','PR':'N America','NI':'N America','IM':'Europe','NO/SE':'Europe','LS':'Africa'}
    D['continent']=D.country.map(C).fillna('Asia');D.to_parquet('work/D.parquet');return D
if __name__=='__main__':
    D=main();print(D.shape,'errors',D.err.notna().sum() if 'err' in D else 0);print(D.continent.value_counts().to_dict());print(sorted(D[D.continent=='Asia'].country.unique()));print('dup',D.dup.sum(),'halves',D.half.value_counts().to_dict(),'sources',D.source.nunique())
