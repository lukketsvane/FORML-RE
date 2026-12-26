"""One number for a kind: does it get every step of its line right? Rows found, by the count, and by the count with what a fork weighs; and how far the whole is off."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
Q=pd.read_pickle('v11/Q.pkl');G=grow
def line(w): t=grow(float(w));return {k:float(np.asarray(t[k])[PAIR[k]==2].sum()) for k in K}
L1=line(1.);r=np.random.default_rng(3)
for n,q in (('goats',Q[Q.mclass=='caprid']),('four-legged',Q[Q.mclass=='quadruped_other']),('ships',Q[Q.mclass=='bronze_age_ship']),('paintings',Q[Q.technique=='painting']),('people',Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])])):
    w=float(W[best(vec(q))]);L=line(w);N={k:int((q.k==k).sum()) for k in K};R={k:int(((q.k==k)&(q.pairs==2)).sum()) for k in K};x=sum((R[k]-N[k]*L[k])**2/max(1e-9,N[k]*L[k]*(1-L[k])) for k in K);y=np.array([sum((r.binomial(N[k],L[k])-N[k]*L[k])**2/max(1e-9,N[k]*L[k]*(1-L[k])) for k in K) for _ in range(4000)])
    print(n,round(w,2),'chance',round(float((y>=x).mean()),3));print('   k    ',*[f'{k:6d}' for k in K]);print('   found',*[f'{R[k]:6d}' for k in K]);print('   by w ',*[f'{N[k]*L[k]:6.1f}' for k in K]);print('   count',*[f'{N[k]*L1[k]:6.1f}' for k in K]);print('   of   ',*[f'{N[k]:6d}' for k in K]);print('   miss count',round(sum(abs(R[k]-N[k]*L1[k]) for k in K),1),'miss w',round(sum(abs(R[k]-N[k]*L[k]) for k in K),1))
print('\nThe number taken from the figures with six limbs alone, and what it says of those with seven to twelve')
for n,q in (('goats',Q[Q.mclass=='caprid']),('four-legged',Q[Q.mclass=='quadruped_other']),('ships',Q[Q.mclass=='bronze_age_ship']),('paintings',Q[Q.technique=='painting']),('people',Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])])):
    s=q[q.k==6];w=6*(s.pairs>2).sum()/(s.pairs==2).sum();L=line(w);KK=range(7,13);N={k:int((q.k==k).sum()) for k in KK};R={k:int(((q.k==k)&(q.pairs==2)).sum()) for k in KK};x=sum(abs(R[k]-N[k]*L[k]) for k in KK);y=np.array([sum(abs(r.binomial(N[k],L[k])-N[k]*L[k]) for k in KK) for _ in range(4000)]);print(n,'w6',round(w,2),'found',list(R.values()),'told',[round(N[k]*L[k],1) for k in KK],'count',[round(N[k]*L1[k],1) for k in KK],'miss',round(x,1),'luck alone',y.mean().round(1),'chance',round(float((y>=x).mean()),3))
