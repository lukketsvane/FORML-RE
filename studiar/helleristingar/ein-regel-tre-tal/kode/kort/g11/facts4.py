"""Facts of the short paper that stand in no other list: long ships, what the painted figures show, continents of the ten first forms, 33 people with eight limbs."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['clear']=E['c1.0']==E.cub_t33;E['m']=E.mclass.str.replace(' ?','',regex=False)
print('columns',[c for c in E.columns][:80])
S=E[(E.m=='bronze_age_ship')&(E.k_t33>=12)];print('ships with 12 or more limbs',len(S),'clear',int(S.clear.sum()))
from weight import pairs as forks
for k,g in S.groupby('k_t33'):
    f=[forks(c) for c in g.cub_t33];fc=[forks(c) for c in g[g.clear].cub_t33];print(int(k),'all',len(g),'rows',sum(x==2 for x in f),'| clear',len(fc),'rows',sum(x==2 for x in fc))
P=E[(E.technique=='painting')&(E.k_t33==6)&E.clear];print('painted six',len(P));print(P.m.value_counts().head(20).to_dict());print(P.country.value_counts().to_dict())

# 33 people with eight limbs, by what was found and by the count
import json as J;print({k:v for k,v in J.load(open('g11/facts2.json')).items() if 'k8' in k or '8' in k} if False else '')
# the ten first forms by continent
for k in range(4,9):
    q=E[E.k_t33==k];t=pd.crosstab(q.cub_t33,q.continent);tc=pd.crosstab(q[q.clear].cub_t33,q[q.clear].continent)
    print(k);print(t.to_string());print(tc.to_string())
