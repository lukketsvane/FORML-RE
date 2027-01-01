"""How many figures luck puts on the wrong side of the line, in a crowd with as many figures and as many limbs: the crowd thrown by nobody, the people, and the people of each continent"""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from weight import *
Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];ROW={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};r=np.random.default_rng(1)
for c in ['all','Africa','Asia','Europe','Oceania']:
    q=P if c=='all' else P[P.continent==c];n={k:int((q.k==k).sum()) for k in K};line={k:round(n[k]*ROW[k]) for k in K}
    M=sum(abs(r.binomial(n[k],ROW[k],20000)-line[k]) for k in K);ob=sum(abs(int((q[q.k==k].pairs==2).sum())-line[k]) for k in K)
    print(f'{c:8s} {len(q):4d} black {ob:3d} usual {np.median(M):4.0f} on average {M.mean():5.1f} so many or more by luck once in {1/max((M>=ob).mean(),1e-9):.0f}')
