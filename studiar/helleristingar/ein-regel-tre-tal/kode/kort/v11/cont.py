import sys;sys.path[:0]=['work']
import warnings;warnings.filterwarnings('ignore')
from weight import *
Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];ROW={k:float(LAW[k][PAIR[k]==2].sum()) for k in K}
for c in ['Africa','Asia','Europe','Oceania','N America','S America']:
    q=P[P.continent==c];X=vec(q);L=LT@X;ok=W[L>L.max()-1.92];print(f'{c:10s} n {len(q)} not rows {int((q.pairs>2).sum())} count {sum((1-ROW[k])*(q.k==k).sum() for k in K):.1f} w {W[best(X)]:.2f} ({ok.min():.2f} to {ok.max():.2f})',{k:f'{int((q[q.k==k].pairs>2).sum())}/{int((q.k==k).sum())}' for k in K},q.country.nunique(),'countries')
print(P.country.value_counts().to_dict())
