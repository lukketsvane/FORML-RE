"""The table at the back of the short paper: what a fork weighs in every crowd that the text names, rows found and rows by the count, and the limits from picking whole places anew by lot. Saves g11/facts6.json"""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);E['pairs']=[int(PAIR[k][IX[k][c]]) for c,k in zip(E.cub_t33,E.k)];E['by']=E.source.astype(str)+'|'+E.site.astype(str);m=E.mclass.str.replace(' ?','',regex=False);man=['anthropomorph','hunter_warrior']
Q=pd.read_pickle('v11/Q.pkl');s=Q.source.astype(str);P=Q[Q.mclass.isin(man)];T=Q[Q.technique=='painting'];O=Q[Q.mclass=='quadruped_other'];G=Q[Q.mclass=='caprid'];A=E[m.isin(man)];TA=E[E.technique=='painting'];F={}
bb=lambda q:q.source.astype(str).str.contains('brandberg')|q.id.astype(str).str.contains('brandberg')
def row(n,q,B=400):
    X=vec(q);rng=np.random.default_rng(1);H=np.array([vec(z) for _,z in q.groupby('by')]);b=[W[best(rng.multinomial(len(H),np.ones(len(H))/len(H))@H)] for _ in range(B)]
    six=q[q.k==6];F[n]=dict(n=len(q),places=len(H),countries=int(q.country.nunique()),rows=int((q.pairs==2).sum()),count=round(float(sum((q.k==k).sum()*LAW[k][PAIR[k]==2].sum() for k in K)),1),w=round(float(W[best(X)]),2),lo=round(float(np.percentile(b,2.5)),2),hi=round(float(np.percentile(b,97.5)),2),six=[int((six.pairs>2).sum()),len(six)]);print(f'{n:38s}',F[n],flush=True)
for n,q in (('ships',Q[Q.mclass=='bronze_age_ship']),('goats',G),('goats Syunik',G[G.source.astype(str)=='armenia-syunik']),('goats Altai',G[G.source.astype(str).str.contains('altai|kalbak|kyzyl')]),('four-legged',O),('four-legged painted',O[O.technique=='painting']),('four-legged cut',O[O.technique!='painting']),
    ('paintings',T),('paintings off the Brandberg',T[~bb(T)]),('paintings, all as read',TA),('paintings off the Brandberg, all as read',TA[~bb(TA)]),
    ('people, name stands',P),('people, name stands, off Namibia',P[P.country!='NA']),('people, name stands, Namibia',P[P.country=='NA']),('people, clear',A[A['c1.0']==A.cub_t33]),('people, all as read',A),('people off Namibia, all as read',A[A.country!='NA']),('people, name stands, no hunters',P[P.mclass=='anthropomorph']),
    ('all clear',Q),('all as read',E)): row(n,q,400 if len(q)<9000 else 100)
json.dump(F,open('g11/facts6.json','w'),indent=1)
