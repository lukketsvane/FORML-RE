"""Three zeros set side by side: how many of 100 clear figures would have to change form if every form were equally common, if only ends forked, if the count held, and what chance gives."""
import sys,json;sys.path.insert(0,'work')
from base import *;from dist import mis,chance;from alpha import grow
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)];rng=np.random.default_rng(5);R={}
EQ={k:np.full(len(LAW[k]),1/len(LAW[k])) for k in range(6,13)};Y=grow(1e-6,12);B=grow(1-1e-6,12)
for n,q in (('all',E),('people',E[E.mclass=='anthropomorph']),('painted',E[E.technique=='painting']),('goats',E[E.mclass=='caprid']),('ships',E[E.mclass=='bronze_age_ship'])):
    O=tab(q);N={k:int(o.sum()) for k,o in O.items() if o.sum()>0};O={k:O[k] for k in N};R[n]={a:round(100*float(mis(O,P)),1) for a,P in (('equal',EQ),('ends',Y),('count',LAW),('rows only',B))};R[n]['chance']=round(100*chance(N,LAW,rng,200)[0],1);R[n]['n']=len(q);print(n,R[n])
json.dump(R,open('work/zeros.json','w'),indent=1)
