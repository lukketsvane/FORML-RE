import sys;sys.path.insert(0,'work')
from openw import *
from scipy.stats import binomtest
E,M,C,S,Z=sets();B8,C8=CODE[8][1],CODE[8][2]
for n,q in Z.items():
    print(n,len(q),q.columns.tolist());r='read' if 'read' in q else 'cub_t33';v=q[(q.k_t33==8)&(q['c1.0']==q[r])];x=[(v[r]==f).sum() for f in CODE[8]];t=q[(q.k==8)] if 'k' in q else v;y=[(t.true==f).sum() for f in CODE[8]] if 'true' in t else None;print('  clear and read',x,'made',y,binomtest(int(x[1]),int(x[1]+x[2])).pvalue)
c=E.catalogue
for n,q in dict(all=E,nogoats=E[c!='caprid'],goats=E[c=='caprid']).items():
    for lab,v in (('clear',q[(q['c1.0']==q.cub_t33)&(q.k_t33==8)]),('stricter',q[(q['c1.5']==q.cub_t33)&(q.k_t33==8)])):
        b,d=[(v.cub_t33==f).sum() for f in (B8,C8)];print(n,lab,b,d,round(binomtest(int(b),int(b+d)).pvalue,3),end=' | ')
    print()
v=E[(E['c1.0']==E.cub_t33)&(E.k_t33==8)&E.cub_t33.isin([B8,C8])];g=v.groupby([v.country,'cub_t33']).size().unstack(fill_value=0);g['n']=g.sum(axis=1);print(g.sort_values('n',ascending=False).head(14))
g=v.groupby([v.catalogue,'cub_t33']).size().unstack(fill_value=0);g['n']=g.sum(axis=1);print(g.sort_values('n',ascending=False).head(14))
