"""How hard do doubtful joints pull a crowd towards the count? Drawings thrown with a known weight, drawn as thick as on rock and read with every doubt let in. And how often the count itself comes within five of eight numbers with a crowd of 4,442."""
import sys,glob,pickle,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
def w(q): return float(W[best(vec(q))])
C=['al','k','true','kr','read','c10','c15','c20','maxr','asked'];c4=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=C);w1=pd.DataFrame(sum((list(pickle.load(open(g,'rb'))) for g in sorted(glob.glob('panel2/weight/drawn_*.pkl'))),[]),columns=C)
def drawn(q):   # the weight in what was really drawn, before it is read
    q=q[q.k.between(6,12)];q=q[[c in IX[int(k)] for c,k in zip(q['true'],q.k)]].copy();q['k_t33']=q.k;q['cub_t33']=q['true'];return w(q)
def go(n,q):
    a=drawn(q);q=q[q.kr.between(6,12)].copy();q['k_t33']=q.kr;q['cub_t33']=q['read'];q=q[[c in IX[int(k)] for c,k in zip(q.cub_t33,q.kr)]];cl=q[q.c10==q.cub_t33];b=[w(q.sample(len(q),replace=True,random_state=s)) for s in range(40)];print(f'{n:14s} thrown as {a:5.2f}  read, all {len(q):5d}: {w(q):5.2f} {np.percentile(b,[2.5,97.5]).round(2)}  clear {len(cl):5d}: {w(cl):5.2f}',flush=True)
go('the count',c4[c4.al==.5])
for a in sorted(w1.al.unique()): go(f'asked {a}',w1[w1.al==a])
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();m=E.mclass.str.replace(' ?','',regex=False)
for n,x in (('ships','bronze_age_ship'),('goats','caprid'),('four-legged','quadruped_other'),('people',None)):
    q=E[m.isin(['anthropomorph','hunter_warrior'])] if x is None else E[m==x];print(n,'as read',len(q),round(w(q),2),'clear',round(w(q[q['c1.0']==q.cub_t33]),2))
A=E[m.isin(['anthropomorph','hunter_warrior'])];n={k:int((A.k_t33==k).sum()) for k in (6,7,8)};r=np.random.default_rng(1);M=np.zeros(40000)
for k in n: z=r.multinomial(n[k],LAW[k],size=40000);M=np.maximum(M,abs(z-n[k]*np.asarray(LAW[k])).max(1))
print('largest miss of eight when thrown by the count: usual',np.median(M).round(1),'five or less',(M<=5.5).mean())
