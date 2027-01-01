"""After the one reading: what else can be told from it. Seen afterwards, not foretold."""
import sys,os;sys.path[:0]=['work']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
d=pd.read_pickle(sys.argv[1] if len(sys.argv)>1 else 'work/chairs9.pkl');print('read',len(d),'limbs',d.k.value_counts().sort_index().to_dict())
print('limbs before',d[~d.new].k.value_counts(normalize=True).sort_index().mul(100).round(0).head(12).to_dict());print('limbs since',d[d.new].k.value_counts(normalize=True).sort_index().mul(100).round(0).head(12).to_dict())
c=d[d.k.between(6,12)].copy();c['k']=c.k.astype(int);c['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(c.k,c['cub'])];c['clear']=c['c1']==c['cub'];rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};V=lambda q:vec(q.rename(columns={'cub':'cub_t33','k':'k_t33'}));w=lambda q:float(W[best(V(q))]) if len(q) else np.nan
def lim(q,B=2000):
    H=np.array([V(q.iloc[[i]]) for i in range(len(q))]);r=np.random.default_rng(3);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=B)@H;return np.percentile(W[np.argmax(R@LT.T,1)],[2.5,97.5]).round(2)
def tell(n,q): s=q[q.k==6];print(f'{n:34s} {len(q):4d} rows {(q.pairs==2).sum():4d} for {sum((q.k==k).sum()*rowp[k] for k in K):6.1f} w {w(q):5.2f} {lim(q) if len(q)>9 else ""} six {(s.pairs==2).sum()} of {len(s)}')
for n,q in (('all',c),('clear',c[c.clear])):
    print('==',n);tell('before 1925',q[~q.new]);tell('since 1925',q[q.new])
    for a,b in ((1400,1700),(1700,1750),(1750,1800),(1800,1850),(1850,1900),(1900,1925),(1925,1950),(1950,1975),(1975,2030)): z=q[(q.y0>=a)&(q.y0<b)];len(z) and tell(f'{a} to {b}',z)
    for m in sorted(q.museum.unique()): tell(m+' before',q[(q.museum==m)&~q.new]) if ((q.museum==m)&~q.new).any() else None;tell(m+' since',q[(q.museum==m)&q.new]) if ((q.museum==m)&q.new).any() else None
def alike(q):
    a=b=0
    for k in K: n=V(q)[SL[k]];m=n.sum();a+=(n*(n-1)).sum();b+=m*(m-1)
    return 100*a/b if b else np.nan
print('pairs with as many limbs that have one form, of 100: before',round(alike(c[~c.new])),'since',round(alike(c[c.new])),'| six limbs',round(alike(c[~c.new&(c.k==6)])),round(alike(c[c.new&(c.k==6)])))
rng=np.random.default_rng(5);n=c.new.values;obs=w(c[~c.new])/w(c[c.new]);H=np.array([V(c.iloc[[i]]) for i in range(len(c))]);g=[]
for _ in range(4000): p=rng.permutation(n);g.append(W[best(H[~p].sum(0))]/W[best(H[p].sum(0))])
print('before over since',round(obs,2),'by dealing the years out by lot as large',round(float((np.array(g)>=obs-1e-9).mean()),4))
