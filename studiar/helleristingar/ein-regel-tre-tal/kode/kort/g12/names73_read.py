"""What three readers saw in the 73. A name stands if two of three saw a person."""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import json,re
from base import *;from weight import *
j=json.load(open('g12/names73/readings.json'))
q=pd.read_csv('g12/names73/order.csv')
for r in j: q[r['reader']]=list(''.join(''.join(s['rows']) for s in sorted(r['sheets'],key=lambda s:s['sheet'])))
def vote(r): v=[r.A,r.B,r.C];c=[x for x in set(v) if v.count(x)>1];return c[0] if c else '?'
q['seen']=q.apply(vote,axis=1);q.to_csv('g12/names73/read.csv',index=False)
o=q[~q.new];OK={'quadruped_other':'AG','caprid':'AG','bronze_age_ship':'S'};print('the 87 read before: stand again',sum(s in OK[m] for s,m in zip(o.seen,o.mclass)),'of',len(o));n=q[q.new];print('the 73:',n.seen.value_counts().to_dict());print(n[n.seen!='P'][['id','A','B','C','seen']].to_string())
Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];bad=set(n.id[n.seen!='P']);R=P[~P.id.isin(bad)]
rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K}
for name,z in (('all 751',P),('only those that stand',R)): print(name,len(z),'rows',int((z.pairs==2).sum()),'for %.1f'%sum((z.k==k).sum()*rowp[k] for k in K),'w %.2f'%W[best(vec(z))],'six',int(((z.k==6)&(z.pairs==2)).sum()),(z.k==6).sum(),'eight',(z.k==8).sum(),'8 to 12',(z.k>=8).sum())
