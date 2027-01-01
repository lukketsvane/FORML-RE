import sys;sys.path.insert(0,'work')
from weight import *
from base import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();s=E.source.astype(str);E['by']=s+'|'+E.site.astype(str);b=s.str.contains('brandberg')
P=E[(E.mclass=='anthropomorph')];c=P[P.k_t33.between(6,12)&(P['c1.0']==P.cub_t33)];print('clear people',len(c),'from the Brandberg',int(b[c.index].sum()))
for n,q in (('people elsewhere',P[~b[P.index]]),('people there',P[b[P.index]]),('painted elsewhere',E[(E.technique=='painting')&~b])):
    r=kind(n,q,'by')[1];print(n,r['n'],round(r['w'],2),round(r['lo'],2),round(r['hi'],2))
