"""The numbers of the short paper that the long edition does not have. Prints them and saves g11/facts2.json."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
from math import comb
F={};D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(4,12)].copy();E['k']=E.k_t33.astype(int);E['cl']=E['c1.0']==E.cub_t33
L6=E[E.k>=6].copy();L6=L6[[c in IX[k] for c,k in zip(L6.cub_t33,L6.k)]];L6['f']=[IX[k][c] for c,k in zip(L6.cub_t33,L6.k)];L6['pairs']=[int(PAIR[k][i]) for k,i in zip(L6.k,L6.f)]
m=L6.mclass.str.replace(' ?','',regex=False);PEO=m.isin(['anthropomorph','hunter_warrior']);GOA=m=='caprid';SHI=m=='bronze_age_ship'
# 1 eight forms, eight numbers: everything the catalogues call a person, nothing set aside
from scipy.stats import chi2
def eight(q,ks=(6,7,8)):
    f=[];c=[];x=0;df=0
    for k in ks: n=np.bincount(q[q.k==k].f,minlength=len(CODE[k])).astype(float);e=n.sum()*np.asarray(LAW[k]);o=np.argsort(-e);f+=n[o].astype(int).tolist();c+=np.round(e[o],1).tolist();x+=((n-e)**2/e).sum();df+=len(e)-1
    return dict(n=int(sum(f)),found=f,count=c,chi2=round(x,2),df=df,p=round(float(chi2.sf(x,df)),3))
cont=pd.read_pickle('v11/Q.pkl').dropna(subset=['continent']).drop_duplicates('country').set_index('country').continent.to_dict();cont['CO']='S America';L6['cont']=L6.country.map(cont)
F['people8']=eight(L6[PEO]);F['goats8']=eight(L6[GOA]);F['ships8']=eight(L6[SHI]);F['people8_code']=[[f'{k}.{j}' for j in np.argsort(-np.asarray(LAW[k]))] for k in (6,7,8)];F['people8_where']=dict(places=int(L6[PEO&(L6.k<=8)].groupby(['source','site']).ngroups),countries=int(L6[PEO&(L6.k<=8)].country.nunique()),continents=L6[PEO&(L6.k<=8)].cont.value_counts().to_dict())
F['paint8']=eight(L6[L6.technique=='painting']);F['people8_not_africa']=eight(L6[PEO&(L6.cont!='Africa')])
# 2 two limbs: one time in how many do two limbs of one figure make a fork
def two(q): return {k:round(comb(k,2)*len(z)/z.pairs.sum(),1) if len(z) else None for k in range(6,13) for z in [q[q.k==k]]}
Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];S=Q[Q.mclass=='bronze_age_ship'];T=Q[Q.technique=='painting'];G=Q[Q.mclass=='caprid']
F['two']=dict(count={k:2*k-5 for k in range(6,13)},paintings=two(T),people=two(P),ships=two(S),goats=two(G),people_all=two(L6[PEO]),paint_all=two(L6[L6.technique=='painting']),rows={k:round(comb(k,2)/2,1) for k in range(6,13)})
exp=lambda q:sum(float(np.dot(np.asarray(LAW[k]),PAIR[k]))*(q.k==k).sum() for k in range(6,13));F['forks']={n:(int(q.pairs.sum()),round(exp(q),1),int(q.pairs.sum()-2*len(q)),round(exp(q)-2*len(q),1)) for n,q in (('paintings',T),('people',P),('ships',S),('goats',G),('people_all',L6[PEO]))}
# 3 the envelope
F['envelope']={n:round(6*(q.pairs[q.k==6]>2).sum()/(q.pairs[q.k==6]==2).sum(),2) for n,q in (('paintings',T),('people',P),('ships',S),('goats',G),('four',Q[Q.mclass=='quadruped_other']))}
# 4 the price of a likeness: two figures with as many limbs have one form
F['price']={k:round(float((np.asarray(LAW[k])**2).sum()),3) for k in range(6,13)}
# 5 rows of many limbs
r=1.;R={}
for k in range(6,28): r*=k/(2*k-5);R[k]=r
F['row']={k:(round(100*v,3),round(1/v,1)) for k,v in R.items()}
F['clear']=dict(all=len(Q),six=int((Q.k==6).sum()),six_three=int(((Q.k==6)&(Q.pairs>2)).sum()));F['longships']={k:(int(((S.k==k)&(S.pairs==2)).sum()),int((S.k==k).sum())) for k in range(6,13)}
json.dump(F,open('g11/facts2.json','w'),indent=1,default=str)
for k,v in F.items(): print(k,json.dumps(v,default=str))
