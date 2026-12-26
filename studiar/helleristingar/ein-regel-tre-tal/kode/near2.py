"""As near.py, for one motif at a time."""
import sys,json;sys.path.insert(0,'work')
from near import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['sk']=E.source.astype(str)+'|'+E.site.astype(str);E['sid']=pd.factorize(E.sk)[0];n=E.sid.max()+1;out={};rng=np.random.default_rng(8)
for name,m in (('people',E.mclass=='anthropomorph'),('human family',E.family=='human'),('painted',E.technique=='painting'),('goats',E.mclass=='caprid'),('other four-legged',E.mclass=='quadruped_other'),('ships',E.mclass=='bronze_age_ship'),('geometric',E.mclass=='geometric')):
    for lab,q in (('all',E[m]),('clear',E[m&(E['c1.0']==E.cub_t33)])):
        wk=q.k_t33.value_counts(normalize=True).to_dict();law_=sum(wk.get(k,0)*(LAW[k]**2).sum() for k in KS);T=table(q);r=rates(T,np.ones(n),wk);b=np.array([rates(T,rng.exponential(size=n),wk) for _ in range(200)]);lo,hi=np.nanpercentile(b,[2.5,97.5],0);far=b[:,3] if np.isfinite(r[3]) else b[:,1];d=b[:,0]-b[:,1:].mean(1) if False else b[:,0]-far;out[f'{name} {lab}']=dict(n=len(q),count=float(law_),rate=r.tolist(),lo=lo.tolist(),hi=hi.tolist(),gap=[float(r[0]-(r[3] if np.isfinite(r[3]) else r[1])),*map(float,np.nanpercentile(d,[2.5,97.5]))])
        print(f'{name:18s}{lab:6s} n {len(q):5d} count {100*law_:.1f} | '+' | '.join(f'{N[i][5:]} {100*r[i]:.0f} [{100*lo[i]:.0f}-{100*hi[i]:.0f}]' for i in range(4))+' | gap %.1f [%.1f-%.1f]'%tuple(100*x for x in out[f'{name} {lab}']['gap']),flush=True)
json.dump(out,open('work/near2.json','w'),indent=1)
