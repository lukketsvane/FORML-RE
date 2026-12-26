"""Square on or from the side: where does the weight of a fork in chairs come from? Both sets, all with six to twelve limbs and the clear ones. Seen afterwards."""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};Y=pd.read_pickle('g12/chairs_year.pkl');Y['k']=Y.k_t33.astype(int);Y['cub']=Y.cub_t33;Y['clear']=Y['c1.0']==Y.cub_t33;Y['new']=Y.year>=1925
N=pd.read_pickle('work/chairs9.pkl');N=N[N.k.between(6,12)].copy();N['k']=N.k.astype(int);N['clear']=N.c1==N['cub'];N['year']=N.y0
c=['set','k','cub','clear','year','new','sym'];D=pd.concat([Y.assign(set='first')[c],N.assign(set='second')[c]],ignore_index=True);D['sym']=D.sym.astype(float);D['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(D.k,D['cub'])]
V=lambda q:vec(q.rename(columns={'cub':'cub_t33','k':'k_t33'}));w=lambda q:float(W[best(V(q))]) if len(q) else np.nan
def lim(q,B=20000):
    H=np.array([V(q.iloc[[i]]) for i in range(len(q))]);r=np.random.default_rng(3);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=B)@H;return np.percentile(W[np.argmax(R@LT.T,1)],[2.5,97.5]).round(2)
def tell(n,q): print(f'{n:52s} {len(q):4d} rows {(q.pairs==2).sum():4d} for {sum((q.k==k).sum()*rowp[k] for k in K):6.1f} w {w(q):6.2f} {lim(q) if len(q)>9 else ""}')
CUT=.85     # as in the test (read9.py)
for cl in (False,True):
    q=D[D.clear] if cl else D;print('== clear' if cl else '== all')
    for s in ('first','second','both'):
        z=q if s=='both' else q[q.set==s]
        tell(f'{s}: square on (a mirror of itself to {CUT})',z[z.sym>=CUT]);tell(f'{s}: from the side',z[z.sym<CUT])
    for a,n in ((False,'before'),(True,'since')): z=q[q.new==a];tell(f'both, {n} 1925: square on',z[z.sym>=CUT]);tell(f'both, {n} 1925: from the side',z[z.sym<CUT])
