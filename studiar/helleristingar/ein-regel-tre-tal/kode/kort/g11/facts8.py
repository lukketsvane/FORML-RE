"""Houses for the table at the back: terraces, flats and schools. Adds to g11/facts6.json"""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from houses import *
import pandas as pd,numpy as np
from weight import *
Q=pd.read_parquet('city/houses_sealed.parquet');Q=Q[Q.clear].copy();print(len(Q),Q.columns.tolist());F=json.load(open('g11/facts6.json'))
Q=Q[Q.k_t33.between(6,12)];Q['k']=Q.k_t33.astype(int);Q['pairs']=[int(PAIR[k][IX[k][c]]) for c,k in zip(Q.cub_t33,Q.k)]
for n,u in (('terraces','terrace'),('flats','flats'),('schools','school')):
    q=Q[Q.use==u];X=vec(q);H=np.array([vec(z) for _,z in q.groupby('city')]);rng=np.random.default_rng(1);b=[W[best(rng.multinomial(len(H),np.ones(len(H))/len(H))@H)] for _ in range(400)];six=q[q.k==6]
    F[n]=dict(n=len(q),places=len(H),rows=int((q.pairs==2).sum()),count=round(float(sum((q.k==k).sum()*LAW[k][PAIR[k]==2].sum() for k in K)),1),w=round(float(W[best(X)]),3),lo=round(float(np.percentile(b,2.5)),3),hi=round(float(np.percentile(b,97.5)),3),six=[int((six.pairs>2).sum()),len(six)]);print(n,F[n])
json.dump(F,open('g11/facts6.json','w'),indent=1)
