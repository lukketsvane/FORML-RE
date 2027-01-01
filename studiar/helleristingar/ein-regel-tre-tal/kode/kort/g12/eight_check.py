import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
from scipy.stats import chi2
Q=pd.read_pickle('v11/Q.pkl');man=['anthropomorph','hunter_warrior']
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);m=E.mclass.str.replace(' ?','',regex=False);E['cl']=E['c1.0']==E.cub_t33
isb=lambda q:q.region.astype(str).str.contains('Brandberg')|q.site.astype(str).str.contains('Brandberg')
def eight(n,q):
    x=0;o=[];mx=0
    for k in (6,7,8): a=vec(q)[SL[k]];e=a.sum()*np.asarray(LAW[k]);x+=((a-e)**2/e).sum();o+=[f'{int(i)}/{j:.0f}' for i,j in zip(a,e)];mx=max(mx,max(abs(int(i)-round(j)) for i,j in zip(a,e)))
    print(f'{n:34s} {int(q.k.between(6,8).sum()):5d} largest miss {mx:3d} chance {chi2.sf(x,5):.4f}  '+' '.join(o))
Z=Q[Q.technique=='painting'];ME=E[m.isin(man)];CL=ME[ME.cl];P=Q[Q.mclass.isin(man)]
for n,q in [('paintings',Z),('paintings not Brandberg',Z[~isb(Z)]),('paintings Brandberg',Z[isb(Z)]),('people stand',P),('people stand not Namibia',P[P.country!='NA']),('people stand Namibia',P[P.country=='NA']),('people all clear',CL),('people all clear not Namibia',CL[CL.country!='NA']),('people all clear Namibia',CL[CL.country=='NA']),('people all',ME),('people all not Namibia',ME[ME.country!='NA']),('fair 562',pd.read_pickle('g12/fair.pkl')),('goats',Q[Q.mclass=='caprid'])]: eight(n,q)
