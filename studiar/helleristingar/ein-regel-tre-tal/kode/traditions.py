"""One number for every tradition: the share of rows among clear figures that are not ships or boats, with the rest as the count says. Is one number enough? How many of 100 figures would still have to change form, and what chance gives. Whole sites resampled."""
import sys,json;sys.path.insert(0,'work')
from triangle import *
def w2(O,it=300):
    w=.3;o=np.concatenate([O[k] for k in KK]);c=np.concatenate([B3[k][1] for k in KK]);r=np.concatenate([B3[k][2] for k in KK])
    for _ in range(it): p=w*r/np.maximum(w*r+(1-w)*c,1e-300);w=float((o*p).sum()/o.sum())
    return w
def fit(q,seed=1,B=300):
    q=q.reset_index(drop=True);O=tab(q);w=w2(O);r=np.random.default_rng(seed);g=list(q.groupby('by').indices.values());b=[w2(tab(q.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])]),150) for _ in range(B)];s=np.array([0,1-w,w]);c=np.array([0,1.,0]);return dict(n=len(q),sites=len(g),w=w,lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),off=off(O,s),chance=chance(O,s,r,120),off_count=off(O,c),chance_count=chance(O,c,r,120),kinds=q.mclass.value_counts().head(3).to_dict(),countries=q.country.value_counts().head(5).to_dict(),painted=float((q.technique=='painting').mean()))
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=A[(A['c1.0']==A.cub_t33)&(A.family!='vessel')]
    P=[p for p,n in E.period.value_counts().items() if n>=60];R=dict(zip(P,Parallel(4)(delayed(fit)(E[E.period==p]) for p in P)))
    for p,r in sorted(R.items(),key=lambda x:x[1]['w']): print(f"{p[:58]:58s} n {r['n']:4d}/{r['sites']:3d} rows {100*r['w']:3.0f} [{100*r['lo']:.0f}-{100*r['hi']:.0f}]  off {r['off']:4.1f} ({r['chance']:.1f})  off the count {r['off_count']:4.1f} ({r['chance_count']:.1f})  {r['countries']}  {r['kinds']} painted {r['painted']:.2f}")
    S=lambda q:q[(q.share>=.97)&(q.ink/q.area>=.95)&(q.holes<=1)&(q.rough<1.12)]
    for p in ('Nordic Stone Age (Hunter-Gatherer)','Nordic Bronze Age'): r=fit(S(E[E.period==p]));print('solid only',p,r['n'],r['sites'],'rows %.0f [%.0f-%.0f]'%(100*r['w'],100*r['lo'],100*r['hi']));R[p+' solid']=r
    json.dump(R,open('work/traditions.json','w'),indent=1,default=float)
