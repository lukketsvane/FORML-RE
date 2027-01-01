"""The rows of Table 1 that came with the chapter on the first stroke: everything with doubtful joints let in, and the clear figures drawn as strokes and as bodies."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured
Q=pd.read_pickle('v11/Q.pkl');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=measured(Q);E['by']=E.source.astype(str)+'|'+E.site.astype(str)
def one(n,q):
    q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=2000);x=vec(q);rows=sum(x[SL[k]][ROW[SL[k]]].sum() for k in K);cnt=sum(x[SL[k]].sum()*C[SL[k]][ROW[SL[k]]].sum() for k in K)
    return f"{n:44s}{len(q):7,} rows {rows:7,.0f} count {cnt:9,.1f} weight {f['one']:.2f} ({lim(b.one)}) held {100*f['held']:.1f} ({lim(b.held)})"
L=[('All clear figures from rock',E),('  doubtful joints let in',A),('  strokes, the body at most twice as broad as a limb',E[E.B<=2]),('  between',E[(E.B>2)&(E.B<=4.5)]),('  bodies, more than 4.5 times as broad',E[E.B>4.5]),('Sketches on a screen',S.assign(by=S['set']))]
print(*Parallel(4)(delayed(one)(*z) for z in L),sep='\n')
x=vec(E);h=fits(x)['held']
for k in K: y=x[SL[k]];p=C[SL[k]][ROW[SL[k]]].sum();print(k,int(y.sum()),f'found {100*y[ROW[SL[k]]].sum()/y.sum():.1f}  count {100*p:.1f}  with .40 held {100*(.4+.6*p):.1f}  with {h:.3f} held {100*(h+(1-h)*p):.1f}')
