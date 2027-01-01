import sys;sys.path.insert(0,'work')
from price import *
E=pd.read_pickle('work/E.pkl');C=E[E.clear]
C=C.assign(place=C.place.astype(str))
f=Fit(['size'])
def show(name,X,fit=f,B=1000):
    r=fit.run(X,B=B);print('%-28s'%name,' '.join('%s %.3f [%.3f-%.3f]'%(c if isinstance(c,str) else c.__name__,m,a,b) for c,m,a,b in zip(fit.cols,r['m'],r['lo'],r['hi'])),'n',r['n'],'places',r['places']);return r
G=dict(all=C,painted=C[C.technique=='painting'],people=C[C.mclass=='anthropomorph'],no_brandberg=C[C.country!='NA'],painted_no_brandberg=C[(C.technique=='painting')&(C.country!='NA')],brandberg=C[C.country=='NA'],pecked_or_engraved=C[C.technique!='painting'],caprid=C[C.mclass=='caprid'],quadruped_other=C[C.mclass=='quadruped_other'],geometric=C[C.mclass.isin(['geometric','geometric_spiral'])],ship=C[C.mclass=='bronze_age_ship'],unclassified=C[C.mclass=='unclassified_motif'])
print('clear at 1.0')
for a,b in G.items(): show(a,b)
print('clear at 1.5')
for a in('all','painted','people','no_brandberg'): show(a,G[a][G[a].clear15])
print('ALL usable, joints in doubt too')
U=dict(all=E,painted=E[E.technique=='painting'],people=E[E.mclass=='anthropomorph'],no_brandberg=E[E.country!='NA'])
for a,b in U.items(): show(a,b)
