"""Where a new limb lands in all 180 drawings of each word: every step, and steps whose joints are all beyond doubt afterwards. Same definitions as clearsteps.py, with all three rounds."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
A=pd.concat([pd.read_pickle(f'work/o_clear{i}.pkl') for i in (0,1,2)]).reset_index(drop=True);out={}
def alpha(H):
    ni=np.array([sum(r[1] for r in R) for R in H.R],float);no=np.array([len(R) for R in H.R])-ni;y=np.array([any(r[1] and r[4] for r in R) for R in H.R]);m=ni>0;g=np.linspace(.02,.98,961);f=lambda x:-np.log(np.where(y[m],ni[m]*x,no[m]*(1-x))/(ni[m]*x+no[m]*(1-x))).sum()
    return dict(steps=len(H),informative=int(m.sum()),alpha=float(g[np.argmin([f(x) for x in g])]),body=float(100*y[m].mean()),body_by_equal_chance=float(100*(ni[m]/(ni[m]+no[m])).mean()))
for n,H in (('all',A),('clear',A[A.clear10==1]),('strict',A[A.clear15==1])):
    r=alpha(H);rng=np.random.default_rng(3);ids=H.groupby('key').indices;ks=list(ids);b=[alpha(H.iloc[np.concatenate([ids[ks[j]] for j in rng.integers(len(ks),size=len(ks))])])['alpha'] for _ in range(100)];r['ci']=[float(np.percentile(b,2.5)),float(np.percentile(b,97.5))];out[n]=r;print(n,r)
json.dump(out,open('work/clearsteps180.json','w'),indent=1)
