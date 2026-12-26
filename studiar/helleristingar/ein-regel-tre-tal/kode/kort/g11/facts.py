"""The numbers of the short paper that are not in the long one, worked out from the data. Writes g11/facts.json."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from weight import *
from scipy.stats import binomtest
Q=pd.read_pickle('v11/Q.pkl');ROW={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};F={'row':{k:round(v,4) for k,v in ROW.items()}}
def ci(q):
    X=vec(q);L=LT@X;ok=W[L>L.max()-1.92];return [round(float(v),2) for v in (W[best(X)],ok.min(),ok.max())]
def tell(q): return dict(n=len(q),black=int((q.pairs>2).sum()),count=round(sum((1-ROW[k])*(q.k==k).sum() for k in K),1),w=ci(q) if len(q)>20 else None,by_k={int(k):[int((q[q.k==k].pairs==2).sum()),int((q[q.k==k].pairs>2).sum())] for k in K},places=int(q.by.nunique()),countries=int(q.country.nunique()))
P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];S=Q[Q.mclass=='bronze_age_ship'];C=Q[Q.catalogue.isin(['anthropomorph','hunter_warrior'])]
F['people']=tell(P);F['ships']=tell(S);F['ship countries']=S.country.value_counts().to_dict();F['people countries']=P.country.value_counts().to_dict()
for c in ['Africa','Asia','Europe','Oceania','N America','S America']: F['people '+c]=tell(P[P.continent==c])
F['people outside Namibia']=tell(P[P.country!='NA']);F['people Namibia']=tell(P[P.country=='NA'])
for t in ('painting','pecking','engraving'): F['people '+t]=tell(P[P.technique==t])
F['techniques']=P.technique.value_counts().to_dict()
F['people by the catalogue']=tell(C);good=json.load(open('work/named.json'));bad=C[C.source.astype(str).isin([str(x) for x in good])];F['people, books whose names follow the outline']=tell(bad);F['people, the other books']=tell(C.drop(bad.index))
F['goats']=tell(Q[Q.mclass=='caprid']);F['four-legged']=tell(Q[Q.mclass=='quadruped_other']);F['paintings']=tell(Q[Q.technique=='painting']);F['all clear']=tell(Q)
F['six limbs, painted']=[int(((Q.technique=='painting')&(Q.k==6)).sum()),int(((Q.technique=='painting')&(Q.k==6)&(Q.pairs>2)).sum())]
D=pd.read_parquet('work/D.parquet');F['D']=len(D);print(D.columns.tolist())
json.dump(F,open('g11/facts.json','w'),indent=1,default=float)
for k,v in F.items():
    if isinstance(v,dict) and 'black' in v: print(f"{k:45s} n {v['n']:5d} black {v['black']:4d} count {v['count']:6.1f} w {v['w']} places {v['places']} countries {v['countries']}")
    else: print(k,str(v)[:300])
