"""Everything with six limbs and no joint in doubt: how many are rows and how many three pairs, by kind, place and way of making"""
import sys;sys.path[:0]=['work','deep/reach']
import pandas as pd,numpy as np
from base import *
from trees import parse
D=pd.read_parquet('work/D.parquet');print(D.columns.tolist());print(len(D))
q=D[usable(D)&~D.dup&(D.k_t33==6)&(D['c1.0']==D.cub_t33)].copy()
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
q['three']=[pairs(c)==3 for c in q.cub_t33];print('all clear six',len(q),int(q.three.sum()))
def t(n,x): a,b=int(x.three.sum()),len(x);print(f'{n:42s}{a:5d} of {b:5d}   one in {b/max(a,1e-9):6.1f}   by the count {b/7:.0f}')
t('painted',q[q.technique=='painting']);p=q[q.technique=='painting'];br=p.source.astype(str).str.contains('brandberg');t('painted, Brandberg',p[br]);t('painted, elsewhere',p[~br])
for c,n in q.catalogue.value_counts().items():
    if n>=15: t(str(c),q[q.catalogue==c])
h=q[q.catalogue.isin(['anthropomorph','hunter_warrior'])]
t('people, catalogue',h)
for c in ('continent','country'):
    if c in q:
        for v,n in h[c].value_counts().items():
            if n>=15: t('people '+str(v),h[h[c]==v])
q.to_pickle('v11/six.pkl')
