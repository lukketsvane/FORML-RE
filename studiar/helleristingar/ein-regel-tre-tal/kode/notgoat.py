"""Is it the goat's own? The paper's other four-legged animals in Syunik, split by what the three readers saw: a goat, or another animal."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[E['c1.0']==E.cub_t33].reset_index(drop=True);s=E.source.astype(str)
def ws(q,B=400,seed=2):
    X=vec(q);G=np.array([vec(q.iloc[j]) for j in q.groupby('by').indices.values()]);rng=np.random.default_rng(seed);b=np.array([W[best(G[rng.integers(len(G),size=len(G))].sum(0))] for _ in range(B)]);return W[best(X)],np.percentile(b,[2.5,97.5])
for b,pat in (('Syunik','^armenia-syunik$'),('Geghama','geghama'),('Altai','altai|kalbak|kyzyl'),('Indus','manp|hodar|thalpan|indus'),('all rock','.')):
    for m in ('caprid','quadruped_other'):
        z=E[s.str.contains(pat)&(E.mclass==m)]
        for v in ('G','A'):
            q=z[z.seen==v]
            if len(q)<15: print(f'{b:8s} called {m:16s} seen as {v} n {len(q)}');continue
            w,l=ws(q);rows=np.mean([PAIR[k][IX[k][c]]==2 for k,c in zip(q.k_t33.astype(int),q.cub_t33)]);cnt=np.mean([LAW[int(k)][0] for k in q.k_t33]);a=q[q.k_t33==6];t=sum(PAIR[6][IX[6][c]]==3 for c in a.cub_t33)
            print(f'{b:8s} called {m:16s} seen as {v} n {len(q):4d} w {w:.2f} [{l[0]:.2f} {l[1]:.2f}] rows {100*rows:.0f}, count {100*cnt:.0f}; six limbs {t} of {len(a)}',flush=True)
