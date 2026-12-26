"""What a figure is called. The catalogue's name stands only where readers who did not know it see the same: a person for a person, an animal for a goat or another four-legged animal, a ship for a ship. Two readers saw every figure, a third those on which they differed; the letter that two give is the reading, and where all three differ there is none. The catalogue's own name is kept as `catalogue`. The sealed tests ran before this, on the catalogue's names."""
import sys,json;sys.path.insert(0,'work')
import pandas as pd,numpy as np
from names_read import load
Q=pd.read_csv('work/names/read.csv',index_col=0,keep_default_na=False);T=pd.read_csv('work/names/third_order.csv',index_col=0,keep_default_na=False).reset_index(drop=True);L=load('work/names/third.json')['C']
T['C']=[L[i//80][i%80] for i in range(len(T))];Q['C']=Q.id.map(dict(zip(T.id,T.C))).fillna('')
def vote(r): v=[x for x in (r.A,r.B,r.C) if x];c=[x for x in set(v) if v.count(x)>1];return c[0] if c else '?'
Q['seen']=Q.apply(vote,axis=1)
OK={'anthropomorph':'P','quadruped_other':'AG','caprid':'AG','bronze_age_ship':'S','stone_age_boat':'S','boat':'S'};Q['stands']=[s in OK[m] for s,m in zip(Q.seen,Q.mclass)];Q.to_csv('work/names/final.csv')
print('two readers agree on %.1f of 100'%(100*(Q.A==Q.B).mean()),'; animals of both kinds taken together %.1f'%(100*((Q.A==Q.B)|(Q.A.isin(['A','G'])&Q.B.isin(['A','G']))).mean()));print('no two of three:',int((Q.seen=='?').sum()))
print(pd.crosstab(Q.mclass,Q.seen).to_string());print(Q.groupby('mclass').stands.agg(['size','sum','mean']).round(2).to_string())
P=Q[Q.mclass=='anthropomorph'];print(P.groupby('country').stands.agg(['size','sum','mean']).sort_values('size',ascending=False).round(2).head(14).to_string())
D=pd.read_parquet('work/D.parquet')
if 'catalogue' in D: D['mclass']=D.catalogue
D['catalogue']=D.mclass;bad=set(Q.id[~Q.stands]);D['mclass']=[m+' ?' if i in bad else m for i,m in zip(D.id,D.mclass)];D['seen']=D.id.map(dict(zip(Q.id,Q.seen)));D.to_parquet('work/D.parquet')
