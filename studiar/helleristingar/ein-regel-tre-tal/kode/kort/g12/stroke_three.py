"""Do the three things that did not fit the plan fit the first stroke? (1) goats and other animals with many limbs do not come back to the level; (2) painted animals lie level and carved ones do not; (3) thin figures are held and stout ones are not."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured
Q=pd.read_pickle('v11/Q.pkl');E=measured(Q);E['k']=E.k_t33.astype(int);E['by']=E.source.astype(str)+'|'+E.site.astype(str);E['m']=E.mclass.str.replace(' ?','',regex=False)
def show(q,B=400):
    if len(q)<12: return f'{len(q):5d}'
    q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=B);return f"{len(q):5d} held {100*f['held']:3.0f} ({lim(b.held)}) w {f['one']:.2f} ({lim(b.one)}) body {q.B.quantile(.1):.1f}-{q.B.median():.1f}-{q.B.quantile(.9):.1f}"
AN=['caprid','quadruped_other'];J=[]
for n,mm in (('goats',['caprid']),('other four-legged',['quadruped_other'])):
    for a,b in ((6,6),(7,7),(8,8),(9,12)):
        q=E[E.mclass.isin(mm)&E.k.between(a,b)];J+=[(f'{n} {a}-{b} limbs, all',q),(f'{n} {a}-{b}, body to 2',q[q.B<=2]),(f'{n} {a}-{b}, body over 3',q[q.B>3])]
A=E[E.m.isin(AN)]
for t in ('painting','carved'):
    q=A[(A.technique=='painting')==(t=='painting')]
    J+=[(f'four-legged, {t}, all',q)]+[(f'four-legged, {t}, body {a} to {b}',q[(q.B>a)&(q.B<=b)]) for a,b in ((0,2),(2,3),(3,4.5),(4.5,1e9))]
for t in ('painting','carved'):
    q=E[(E.technique=='painting')==(t=='painting')]
    J+=[(f'everything, {t}, all',q)]+[(f'everything, {t}, body {a} to {b}',q[(q.B>a)&(q.B<=b)]) for a,b in ((0,2),(2,3),(3,4.5),(4.5,1e9))]
for (n,_),r in zip(J,Parallel(4)(delayed(show)(q) for _,q in J)): print(f'{n:52s}',r)
