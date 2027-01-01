"""Limits for the clear chairs of each set, by picking single chairs anew by lot many times, with three seeds"""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
C=pd.read_parquet('work/o_chairs_open.parquet').rename(columns={'cub_t33':'cub','c1.0':'c1','k_t33':'k'});N=pd.read_pickle('work/chairs9.pkl')
print({n:int(len(q)) for n,q in (('first',C),('new',N))},'first six to twelve',int(C.k.between(6,12).sum()))
f=lambda q:q[q.k.between(6,12)&(q.c1==q.cub)].assign(k=lambda x:x.k.astype(int)).rename(columns={'cub':'cub_t33','k':'k_t33'});a,b=f(C),f(N);both=pd.concat([a[['k_t33','cub_t33']],b[['k_t33','cub_t33']]])
for n,q in (('first',a),('new',b),('both',both)):
    H=np.array([vec(q.iloc[[i]]) for i in range(len(q))]);o=[]
    for s in (1,2,3): r=np.random.default_rng(s);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=20000)@H;x=W[np.argmax(R@LT.T,1)];o.append(tuple(np.percentile(x,[2.5,97.5]).round(2)))
    L=LT@vec(q);ok=W[L>L.max()-1.92];print(n,len(q),'w',round(float(W[best(vec(q))]),2),'by lot',o,'by likelihood',round(float(ok.min()),2),round(float(ok.max()),2))
