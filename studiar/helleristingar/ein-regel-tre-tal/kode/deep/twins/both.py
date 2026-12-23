"""home or away, both halves laid together: the numbers in the text"""
import sys;sys.path.insert(0,'deep/twins')
from test import *
also_atlas();o={k:[] for k in('home','next','indus','armenia')};E={k:[] for k in o}
for h in (0,1):
    d=table(h);e,X,Y,U,n=load(h,PEOPLE,d);W=duel(e,X,Y,U,HOME,AWAY);o['home'].append(W);E['home'].append(e);W=duel(e,X,Y,U,NEXT,OTHER);o['next'].append(W);E['next'].append(e)
    e,X,Y,U,n=load(h,GOATS,d);W=duel(e,X,Y,U,HOME,AWAY)
    for k,m in (('armenia',(e.country=='AM').values),('indus',(e.source=='manp-indus').values)): o[k].append(W[m]);E[k].append(e[m])
for k in o: x=rocks(pd.concat(E[k]),np.concatenate(o[k]));print(k,'%.3f (%.3f to %.3f; %d figures, %d rocks)'%x)
