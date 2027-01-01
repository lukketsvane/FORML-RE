"""The numbers the short paper would stand on: six limbs on every continent, the number of pairs for each kind, and every form's share against the count"""
import sys,json;sys.path[:0]=['work']
import warnings;warnings.filterwarnings('ignore')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();s=E.source.astype(str);E['by']=s+'|'+E.site.astype(str);E['br']=s.str.contains('brandberg');E.loc[E.region.astype(str).str.contains('Karelia'),'continent']='Europe'   # the White Sea and Lake Onega
Q=E[E.k_t33.between(6,12)&(E['c1.0']==E.cub_t33)].copy();Q['k']=Q.k_t33.astype(int);Q['i']=[IX[k][c] for k,c in zip(Q.k,Q.cub_t33)];Q['pairs']=[PAIR[k][i] for k,i in zip(Q.k,Q.i)]
print('clear',len(Q),'| continents',Q.continent.value_counts().to_dict())
print('mclass',Q.mclass.value_counts().head(16).to_dict())
P=Q[Q.mclass=='anthropomorph'];C=Q[Q.catalogue.isin(['anthropomorph','hunter_warrior'])]
from scipy.stats import beta
def six(q): q=q[q.k==6];a,n=int((q.pairs==3).sum()),len(q);return f"{a:3d} of {n:4d}, one in {n/max(a,1e-9):5.1f}, of 100: {100*a/max(n,1):4.1f} [{100*beta.ppf(.025,a+.5,n-a+.5):.1f} {100*beta.ppf(.975,a+.5,n-a+.5):.1f}]"
print('six limbs; the count 14.3 of 100')
for nm,q in (('people by eye',P),('people by the catalogue',C),('painted',Q[Q.technique=='painting']),('all',Q)):
    print(nm,six(q));
    for c in ('Africa','Asia','Europe','Oceania','North America','South America'): print('   ',c,six(q[q.continent==c]))
print('seven limbs; the count 33.3 of 100')
def sev(q): q=q[q.k==7];a,n=int((q.pairs==3).sum()),len(q);return f"{a:3d} of {n:4d}, of 100: {100*a/max(n,1):4.1f}"
for nm,q in (('people by eye',P),('people by the catalogue',C),('painted',Q[Q.technique=='painting'])):
    print(nm,sev(q),{c:sev(q[q.continent==c]) for c in ('Africa','Asia','Europe','Oceania','North America','South America')})
print('\nnumber of pairs, by limbs: found / by the count')
kinds={'people':P,'people cat':C,'painted':Q[Q.technique=='painting'],'people or painted':Q[(Q.mclass=='anthropomorph')|(Q.technique=='painting')],'ships':Q[Q.mclass=='bronze_age_ship'],'goats':Q[Q.mclass=='caprid'],'four-legged':Q[Q.mclass=='quadruped_other']}
law={k:np.array([LAW[k][PAIR[k]==c].sum() for c in range(2,7)]) for k in K}
for k in K: print(k,'count',np.round(100*law[k]).astype(int),{n:np.bincount(q[q.k==k].pairs-2,minlength=5).tolist() for n,q in kinds.items()})
print('mean pairs by the count',{k:round(float((LAW[k]*PAIR[k]).sum()),2) for k in K},'limbs in pairs of 100',{k:round(200*float((LAW[k]*PAIR[k]).sum())/k) for k in K})
Q.to_pickle('v11/Q.pkl')
