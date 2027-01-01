"""The fourteen people of the Syunik book whose name stands, and the figures of other kinds elsewhere: is the tracer heard?"""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[E['c1.0']==E.cub_t33].reset_index(drop=True);s=E.source.astype(str)
for b,pat in (('Syunik','^armenia-syunik$'),('Geghama','geghama'),('Altai','altai|kalbak|kyzyl'),('Indus','manp|hodar|thalpan|indus')):
    for m in ('anthropomorph',):
        q=E[s.str.contains(pat)&(E.mclass==m)]
        if len(q)<3: print(b,m,len(q));continue
        x=vec(q);rng=np.random.default_rng(1);G=np.array([vec(q.iloc[[i]]) for i in range(len(q))]);bs=[W[best(G[rng.integers(len(G),size=len(G))].sum(0))] for _ in range(500)]
        rows=np.mean([PAIR[k][IX[k][c]]==2 for k,c in zip(q.k_t33.astype(int),q.cub_t33)]);cnt=np.mean([LAW[int(k)][0] for k in q.k_t33])
        print(f'{b:8s} people whose name stands n {len(q)} w {W[best(x)]:.2f} [{np.percentile(bs,2.5):.2f} {np.percentile(bs,97.5):.2f}] rows {100*rows:.0f} of 100, by the count {100*cnt:.0f}')
