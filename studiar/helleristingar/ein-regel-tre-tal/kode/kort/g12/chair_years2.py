import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
from scipy.stats import fisher_exact
c=pd.read_pickle('g12/chairs_year.pkl');rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};c=c[c.year.notna()].copy();c['by']=c.year.astype(int).astype(str)+c.name.astype(str).where(~c.name.astype(str).str.contains('ukjent|^Chair$|^Stol'),c.id.astype(str))
def w(q): return round(float(W[best(vec(q))]),2)
def bs(q,B=300):
    r=np.random.default_rng(1);H=np.array([vec(z) for _,z in q.groupby('by')]);return [round(float(v),2) for v in np.percentile([W[best(r.multinomial(len(H),np.ones(len(H))/len(H))@H)] for _ in range(B)],[2.5,97.5])]
def show(n,q):
    rows=int((q.pairs==2).sum());e=sum((q.k==k).sum()*rowp[k] for k in K);print(f'{n:34s} n {len(q):4d} rows {rows:3d} for {e:5.1f}  w {w(q):5.2f} {bs(q)}  six: {int(((q.k==6)&(q.pairs==2)).sum())} of {int((q.k==6).sum())} for {(q.k==6).sum()*6/7:.1f}')
for lab,q in (('as read',c),('clear',c[c.clear])):
    print('==',lab)
    for a,b in ((1400,1700),(1700,1800),(1800,1850),(1850,1900),(1900,1925),(1925,1950),(1950,1975),(1975,2030),(1400,1900),(1900,2030),(1400,1925),(1925,2030)):
        z=q[(q.year>=a)&(q.year<b)]
        if len(z): show(f'{a} to {b}',z)
a=c[c.year<1900];b=c[c.year>=1900];print('Fisher six, as read',fisher_exact([[((a.k==6)&(a.pairs==2)).sum(),((a.k==6)&(a.pairs>2)).sum()],[((b.k==6)&(b.pairs==2)).sum(),((b.k==6)&(b.pairs>2)).sum()]])[1])
