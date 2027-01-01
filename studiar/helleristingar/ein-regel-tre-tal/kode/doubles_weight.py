import sys;sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet').set_index('i');o=pd.read_pickle('work/doubles.pkl');bad=set(D.id.reindex(o[o.r>.8].b))
for n,q,by in jobs():
    q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)]
    if len(q)<20 or n in('sketches','chairs','mammals','other animals'): continue
    z=q[~q.id.isin(bad)] if 'id' in q else q;X,Y=vec(q),vec(z);a=X[SL[6]];b=Y[SL[6]]
    print(f"{n:18s} {len(q):5d} -> {len(z):5d} | w {W[best(X)]:.3f} -> {W[best(Y)]:.3f} | three pairs {int(a[PAIR[6]==3].sum())} of {int(a.sum())} -> {int(b[PAIR[6]==3].sum())} of {int(b.sum())}")
