import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
Q=pd.read_pickle('v11/Q.pkl');man=['anthropomorph','hunter_warrior']
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);E['pairs']=[int(PAIR[k][IX[k][c]]) for c,k in zip(E.cub_t33,E.k)];E['by']=E.source.astype(str)+'|'+E.site.astype(str);m=E.mclass.str.replace(' ?','',regex=False);E['cl']=E['c1.0']==E.cub_t33
isb=lambda q:q.region.astype(str).str.contains('Brandberg')|q.site.astype(str).str.contains('Brandberg')
rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K}
def line(n,q,B=6000):
    H=np.array([vec(z) for _,z in q.groupby('by')]);r=np.random.default_rng(1);b=[]
    for _ in range(6): R=r.multinomial(len(H),np.ones(len(H))/len(H),size=B//6)@H;b.append(W[np.argmax(R@LT.T,1)])
    b=np.concatenate(b);lo,hi=np.percentile(b,[2.5,97.5]);print(f'{n:32s} {len(q):6d} places {len(H):5d} rows {(q.pairs==2).sum():5d} count {sum((q.k==k).sum()*rowp[k] for k in K):7.1f} w {W[best(vec(q))]:.3f} limits {lo:.3f} {hi:.3f}',flush=True)
Z=Q[Q.technique=='painting'];ME=E[m.isin(man)];PE=E[E.technique=='painting']
for n,q in [('Ships',Q[Q.mclass=='bronze_age_ship']),('Goats',Q[Q.mclass=='caprid']),('Other four-legged',Q[Q.mclass=='quadruped_other']),('Paintings',Z),(' not from the Brandberg',Z[~isb(Z)]),(' doubtful let in',PE),('People, names stand',Q[Q.mclass.isin(man)]),(' not from Namibia',Q[Q.mclass.isin(man)&(Q.country!='NA')]),('People, all clear',ME[ME.cl]),('People, doubtful let in',ME),(' not from Namibia',ME[ME.country!='NA']),('All clear',Q)]: line(n,q)
