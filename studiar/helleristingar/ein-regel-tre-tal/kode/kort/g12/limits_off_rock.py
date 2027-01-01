"""Limits for what is not from rock, with many draws: mammals, other real animals and chairs one by one, houses by whole cities"""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K}
def tell(n,H):
    X=H.sum(0);o=[]
    for s in (1,2,3): r=np.random.default_rng(s);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=20000)@H;x=W[np.argmax(R@LT.T,1)];o.append([round(float(v),3) for v in np.percentile(x,[2.5,97.5])])
    print(n,int(X.sum()),'groups',len(H),'rows',int(sum(X[SL[k]][PAIR[k]==2].sum() for k in K)),'count %.1f'%sum(X[SL[k]].sum()*rowp[k] for k in K),'w',round(float(W[best(X)]),3),o,flush=True)
O=pd.read_parquet('work/o_organisms_open.parquet');O=O[O.share>=.8];M=O[O.set.str.contains('mammal')];A=O[O.set=='animal'];C=pd.read_parquet('work/o_chairs_open.parquet')
for n,q in (('mammals',M),('other real animals',A),('chairs',C)): q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)];tell(n,np.array([vec(q.iloc[[i]]) for i in range(len(q))]))
H=pd.read_parquet('city/houses_sealed.parquet');H=H[H.clear&H.k_t33.between(6,12)]
for n,u in (('flats','flats'),('schools','school'),('terraces','terrace')): q=H[H.use==u];tell(n,np.array([vec(z) for _,z in q.groupby('city')]))
N=pd.read_pickle('work/chairs9.pkl').rename(columns={'cub':'cub_t33','k':'k_t33'});q=N[N.k_t33.between(6,12)&(N.c1==N.cub_t33)].assign(k_t33=lambda x:x.k_t33.astype(int));tell('chairs, six more museums',np.array([vec(q.iloc[[i]]) for i in range(len(q))]))
