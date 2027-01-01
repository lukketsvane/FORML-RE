import sys;sys.path.insert(0,'work');sys.argv=sys.argv[:1]
import warnings;warnings.filterwarnings('ignore')
from openw import *
E,M,C,S,Z=sets();c=E.mclass;E['clear']=E['c1.0']==E.cub_t33;PR={k:float(next(l for l,p in zip(LAW[k],PAIR[k]) if p==2)) for k in range(6,11)}
A={'nine seven five three two':{6:.9,7:.7,8:.5,9:.3,10:.2},'hundredths':{6:.86,7:.67,8:.48,9:.34,10:.22},'exact':PR};rng=np.random.default_rng(1)
b=4.55
for n,m in (('all clear',E.clear),('people',E.clear&c.isin(['anthropomorph','hunter_warrior'])),('ships',E.clear&(c=='bronze_age_ship')),('goats',E.clear&(c=='caprid')),('painted',E.clear&(E.technique=='painting'))):
    z=E[m&E.k_t33.between(6,10)].k_t33.to_numpy().astype(int);X=z[rng.integers(len(z),size=(400000,30))];r=(rng.random(X.shape)<np.vectorize(PR.get)(X)).sum(1)
    for a,P in A.items(): d=r-np.vectorize(P.get)(X).sum(1);print(f'{n:10s}{a:26s} leans {d.mean():+.2f} rows; outside the grey {np.mean(np.abs(d)>b):.3f}, that is one time in {1/np.mean(np.abs(d)>b):.0f}')
