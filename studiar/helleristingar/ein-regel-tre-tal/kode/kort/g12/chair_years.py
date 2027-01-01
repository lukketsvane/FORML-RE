"""Do chairs lose a fork with the years? Every chair read by the program with six to twelve limbs, with the year and the name that the museum gives it (from the author's own page Stolen i profil in the repository)."""
import re,json,sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
t=open('FORML-RE/traktat/ressurssider/stolen-i-profil.html',encoding='utf8').read()
rec={}
for m in re.finditer(r'\[(-?\d{3,4}|null),"(M[^"]*)","(https?://[^"]*)","((?:[^"\\]|\\.)*)",([^\]]*)\]',t):
    y,p,u,n,_=m.groups();i=re.search(r'(NMK\.[\d.]+\w*|O\d+|OK-[\w.-]+)',u);rec[i.group(1) if i else u]=(None if y=='null' else int(y),n,u)
print('records',len(rec),list(rec.items())[:2])
C=pd.read_parquet('work/o_chairs_open.parquet');C['year']=[rec.get(str(i),(None,))[0] for i in C.id];C['name']=[rec.get(str(i),(None,''))[1] for i in C.id];print('chairs',len(C),'with a year',C.year.notna().sum())
from base import *;from weight import *
C['k']=C.k_t33;c=C[C.k.between(6,12)].copy();c['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(c.k,c.cub_t33)]
c['clear']=c['c1.0']==c.cub_t33;c.to_pickle('g12/chairs_year.pkl')
s=c[c.k==6];print(s.year.isna().sum(),'without a year');print(s[s.clear].sort_values('year')[['id','year','name','pairs']].to_string())
for lab,q in (('all six',s),('clear six',s[s.clear]),('all 6-12',c)):
    q=q[q.year.notna()];b=pd.cut(q.year,[1000,1700,1800,1900,1930,2030]);print(lab,q.groupby(b).agg(n=('pairs','size'),rows=('pairs',lambda v:(v==2).sum())).T.to_string())
