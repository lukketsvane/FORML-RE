"""The clear figures whose names stand, kind by kind: how many were held in the slimmest third, the middle and the broadest, and in six steps from stroke to body. The people are the exception."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured
Q=pd.read_pickle('v11/Q.pkl');E=measured(Q);E['k']=E.k_t33.astype(int);E['by']=E.source.astype(str)+'|'+E.site.astype(str)
def show(q,B=600):
    if len(q)<15: return f'{len(q):5d}'
    q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=B);return f"{len(q):5d} held {100*f['held']:3.0f} ({lim(b.held)}) w {f['one']:.2f} ({lim(b.one)}) body {q.B.quantile(.1):.1f}-{q.B.median():.1f}-{q.B.quantile(.9):.1f}"
MAN=['anthropomorph','hunter_warrior'];G=[('ships',E.mclass=='bronze_age_ship'),('goats',E.mclass=='caprid'),('four',E.mclass=='quadruped_other'),('people whose names stand',E.mclass.isin(MAN)),('people with a question mark',E.mclass.isin([m+' ?' for m in MAN])),('people not from Namibia',E.mclass.isin(MAN)&(E.country!='NA')),('the unnamed and the rest',~E.mclass.str.replace(' ?','',regex=False).isin(MAN+['bronze_age_ship','caprid','quadruped_other']))]
J=[]
for n,m in G:
    q=E[m];t=np.minimum((q.groupby('k').B.rank(pct=True)*3-1e-9).astype(int),2)
    J+=[(f'{n}, third {j+1}',q[t==j]) for j in range(3)]+[(f'{n}, body {a} to {b}',q[(q.B>a)&(q.B<=b)]) for a,b in ((0,1.3),(1.3,2),(2,3),(3,4.5),(4.5,6),(6,1e9))]
for (n,_),r in zip(J,Parallel(4)(delayed(show)(q) for _,q in J)): print(f'{n:48s}',r)
