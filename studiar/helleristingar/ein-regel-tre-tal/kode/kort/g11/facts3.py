"""More numbers of the short paper: the crowds in the trough, and how the people come out however they are chosen. Saves g11/facts3.json"""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,pickle
from base import *;from weight import *
F={};D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);E['f']=[IX[k][c] for c,k in zip(E.cub_t33,E.k)];E['pairs']=[int(PAIR[k][i]) for k,i in zip(E.k,E.f)];E['cl']=E['c1.0']==E.cub_t33;m=E.mclass.str.replace(' ?','',regex=False);E['by']=E.source.astype(str)+'|'+E.site.astype(str)
PEO=m.isin(['anthropomorph','hunter_warrior']);Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])]
def lim(q,B=400):
    X=vec(q);rng=np.random.default_rng(1);G=np.array([vec(z) for _,z in q.groupby('by')]);b=[W[best(G[rng.integers(len(G),size=len(G))].sum(0))] for _ in range(B)];return [round(float(W[best(X)]),2),round(float(np.percentile(b,2.5)),2),round(float(np.percentile(b,97.5)),2)]
A=E[PEO];F['people all']=dict(n=len(A),places=int(A.by.nunique()),countries=int(A.country.nunique()),weight=lim(A))
B=A[A.cl];F['people clear, by the catalogues']=dict(n=len(B),places=int(B.by.nunique()),countries=int(B.country.nunique()),weight=lim(B))
F['people clear, name stands']=dict(n=len(P),weight=lim(P))
row=lambda q,ks:(int((q[q.k.isin(ks)].pairs==2).sum()),round(float(sum((q.k==k).sum()*LAW[k][PAIR[k]==2].sum() for k in ks)),1),int(q.k.isin(ks).sum()))
K8=range(8,13)
for n,q in (('people all',A),('people clear, by the catalogues',B),('people clear, name stands',P),('ships',Q[Q.mclass=='bronze_age_ship']),('goats',Q[Q.mclass=='caprid'])): F['rows of 8 to 12, '+n]=row(q,K8);F['weight of 8 to 12, '+n]=lim(q[q.k>=8],4000 if 'catalogues' in n else 400)
import glob
for n in ('people','goats','ships'):
    g=pickle.load(open(f'v11/level/{n}_page.pkl','rb'));z=pd.DataFrame(dict(k=g['k'],pairs=g['pairs'],id=g['id']));c=z.pairs.value_counts().sort_index().to_dict();e={int(p):round(float(sum((z.k==k).sum()*LAW[k][PAIR[k]==p].sum() for k in K8)),1) for p in range(2,7)};q=Q[Q.id.isin(z.id)];F['trough '+n]=dict(n=len(z),forks={int(a):int(b) for a,b in c.items()},count=e,highest=round(float(g['HH'].max()/27),2),countries=int(q.country.nunique()),places=int(q.by.nunique()))
F['all clear']=dict(n=len(Q),weight=lim(Q));al=E;F['everything read']=dict(n=len(al),weight=lim(al,100))
F['clear share people']=round(len(B)/len(A),3)
json.dump(F,open('g11/facts3.json','w'),indent=1)
for k,v in F.items(): print(k,json.dumps(v))
