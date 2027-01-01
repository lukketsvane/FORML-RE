"""Clear figures only: share with every limb on one axis, by number of limbs, against the count; and how the rest are shared among the other forms."""
import sys,json;sys.path.insert(0,'work')
from base import *;from openjoints_run import ONE as _O;O1={k:int(v[0]) for k,v in _O.items()};from openjoints3 import rows
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);out={}
def share(q,ks,B=400):
    y=np.array([c==forms(k,True)[O1[k]] for k,c in zip(q.k_t33,q.cub_t33)]);k=q.k_t33.to_numpy();g=list(q.groupby('by').indices.values());rng=np.random.default_rng(2);r={}
    b=[np.concatenate([g[j] for j in rng.integers(len(g),size=len(g))]) for _ in range(B)]
    for K in ks:
        m=k==K
        if m.sum()<15: continue
        v=[y[i][k[i]==K].mean() for i in b if (k[i]==K).sum()>3];r[K]=(int(m.sum()),float(y[m].mean()),float(np.percentile(v,2.5)),float(np.percentile(v,97.5)))
    return r
def rest(O):
    """score of the count among the forms that are not rows"""
    ax_=lambda k:np.arange(len(LAW[k]))==O1[k];P={k:np.where(ax_(k),0,LAW[k]) for k in O};P={k:p/p.sum() for k,p in P.items() if k>6};Q={k:np.where(ax_(k),0,O[k]).astype(float) for k in P};return Q,P
def score(Q,P):
    a=b=0
    for k in Q:
        n=Q[k].sum()
        if n<2: continue
        m=P[k]>0;f=Q[k][m]/n;u=1/m.sum();a+=n*(((f-P[k][m])**2).sum()-(1-(f**2).sum())/(n-1));b+=n*(((f-u)**2).sum()-(1-(f**2).sum())/(n-1))
    return 1-a/b
print('count',{k:round(float(LAW[k][O1[k]].sum()),3) for k in range(6,13)})
for c in ('c1.0','c1.5'):
    C=E[(E[c]==E.cub_t33)&E.k_t33.between(6,12)]
    for n,q in (('all',C),('person',C[C.mclass=='anthropomorph']),('human',C[C.family=='human']),('painted',C[C.technique=='painting']),('geometric',C[C.mclass=='geometric']),('four-legged',C[C.mclass=='quadruped_other']),('goat',C[C.mclass=='caprid']),('ship',C[C.mclass=='bronze_age_ship']),('not rows classes',C[C.family.isin(['human'])|(C.technique=='painting')])):
        q=q.reset_index(drop=True);r=share(q,range(6,13));out[f'{c} {n}']=r;O=tab(q);Q,P=rest(O);N=int(sum(v.sum() for v in Q.values()))
        rng=np.random.default_rng(1);t=[score({k:rng.multinomial(int(Q[k].sum()),P[k]).astype(float) for k in Q},P) for _ in range(300)] if N>20 else [np.nan];w=fit1(lambda w:loglik(O,rows(w)),0.,.98,50)
        print(f'{c} {n:16s} n {len(q):5d} rows {w:.2f} count {explained(O,LAW):.2f} with rows {explained(O,rows(w)):.2f} | '+' '.join(f'{k}:{100*v[1]:.0f}[{100*v[2]:.0f}-{100*v[3]:.0f}]({v[0]})' for k,v in r.items())+f' | rest n {N} score {score(Q,P):.2f} (true {np.mean(t):.2f} [{np.percentile(t,2.5):.2f}-{np.percentile(t,97.5):.2f}])',flush=True)
json.dump(out,open('work/clearcurve.json','w'))
