import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import pandas as pd,numpy as np,pickle
from base import usable
from mlib import *
from collections import Counter
D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup].copy();U['place']=U.source.astype(str)+'|'+U.site.astype(str)
E=U[U.k_t33.between(4,16)].copy()
# map every code to my own canonical code
m={c:canon(read(c)) for c in E.cub_t33.unique()};E['form']=E.cub_t33.map(m)
print('codes that differ from mine',sum(a!=b for a,b in m.items()),'of',len(m))
F={k:{r['code']:i for i,r in enumerate(table(k))} for k in range(4,17)}
E['ix']=[F[k].get(f,-1) for k,f in zip(E.k_t33,E.form)];print('figures 4-16',len(E),'not in list',(E.ix<0).sum())
E['clear']=(E['c1.0']==E.cub_t33);E['clear15']=(E['c1.5']==E.cub_t33)
T={k:table(k) for k in range(4,17)}
for x in('size','mir','trip','pairs','row'): E[x]=[T[k][i][x] for k,i in zip(E.k_t33,E.ix)]
E[['id','k_t33','cub_t33','form','ix','clear','clear15','c1.0','c1.5','size','mir','trip','pairs','row','mclass','technique','source','site','place','country','continent','region','share']].to_pickle('work/E.pkl')
print(E.groupby('k_t33').agg(n=('id','size'),clear=('clear','sum'),clear15=('clear15','sum'),places=('place','nunique')).T.to_string())
print('places',E.place.nunique());print(E.technique.value_counts().head(12));print(E.mclass.value_counts().head(20));print(E.country.value_counts().head(25))
