import sys;sys.path.insert(0,'work')
from strung2 import *
E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(6,12)];E['place']=E.place.astype(str)
E['q']=[KEY.get((int(k),cn(c))) for k,c in zip(E.k_t33,E['c1.0'])];E=E[E.q.notna()];E['s']=[q[0] for q in E.q];E['j']=[q[1] for q in E.q]
print('figures that can be merged',len(E),'with two ways or more',int(E.s.map(lambda s:s in PR).sum()))
X=E[E.s.map(lambda s:s in PR)];top=X.s.value_counts().head(7)
for s,n in top.items():
    g=X[X.s==s];print(s,n,'forms',[c for _,c in S0[s]],'count',(PR[s]*n).round(1).tolist())
    for a,m in (('all',g),('people',g[g.mclass=='anthropomorph']),('goats',g[g.mclass=='caprid']),('four-legged',g[g.mclass=='quadruped_other']),('ships',g[g.mclass=='bronze_age_ship']),('painted',g[g.technique=='painting']),('clear',g[g.clear])): print('   %-12s'%a,len(m),np.bincount(m.j,minlength=len(PR[s])).tolist(),'count',(PR[s]*len(m)).round(1).tolist())
# places whole: does the misfit grow when whole places are drawn again? and one figure per place and class
rng=np.random.default_rng(4);one=X.sample(frac=1,random_state=1).drop_duplicates(['place','s']);run('one per place and class',one.k_t33,one['c1.0'])
