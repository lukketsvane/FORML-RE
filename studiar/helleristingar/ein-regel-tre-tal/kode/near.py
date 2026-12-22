"""How often two figures with equally many limbs share a form, by distance: every figure, clear figures, and clear figures of one motif; intervals from random weights on sites."""
import sys,json;sys.path.insert(0,'work')
from base import *
KS=range(6,13);N=['same site','same country','same continent','other continent']
def table(q,strata=None):
    """per number of limbs (and motif): counts by site and form, with the country and continent of every site"""
    T=[]
    for key,g in q.groupby(['k_t33']+([strata] if strata else [])):
        k=key[0] if isinstance(key,tuple) else key;c=pd.crosstab(g.sk,g.cub_t33)
        if len(c)<2 and c.to_numpy().sum()<2: continue
        m=g.drop_duplicates('sk').set_index('sk').loc[c.index];T.append((int(k),c.to_numpy(float),m.sid.to_numpy(),pd.factorize(m.country)[0],pd.factorize(m.continent)[0]))
    return T
def rates(T,w,wk):
    P=np.zeros((13,4,2))
    for k,X,s,a,b in T:
        v=w[s];S=X.sum(1);z=np.zeros((4,2));z[0]=((v*S*(S-1)).sum()/2,(v[:,None]*X*(X-1)).sum()/2)
        def cross(g):
            n=g.max()+1;U=np.zeros((n,X.shape[1]));np.add.at(U,g,X*v[:,None]);u=U.sum(1);return np.array([((u**2).sum()-((v*S)**2).sum())/2,((U**2).sum()-((v[:,None]*X)**2).sum())/2])
        A,B,C=cross(a),cross(b),cross(np.zeros(len(v),int));z[1]=A;z[2]=B-A;z[3]=C-B;P[k]+=z
    r=np.array([[P[k,i,1]/P[k,i,0] if P[k,i,0]>0 else np.nan for i in range(4)] for k in KS]);W=np.array([wk.get(k,0) for k in KS])[:,None]*np.isfinite(r);return np.nansum(r*W,0)/W.sum(0)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['sk']=E.source.astype(str)+'|'+E.site.astype(str);E['sid']=pd.factorize(E.sk)[0];wk=E.k_t33.value_counts(normalize=True).to_dict();law_=sum(wk[k]*(LAW[k]**2).sum() for k in KS);out={'count':float(law_)};rng=np.random.default_rng(3);n=E.sid.max()+1
    C=E[E['c1.0']==E.cub_t33];C2=E[E['c1.5']==E.cub_t33];one={k:forms(k,True) for k in KS}
    from openjoints_run import ONE;R=C[[c!=one[k][int(ONE[k][0])] for k,c in zip(C.k_t33,C.cub_t33)]]
    for name,q,st in (('all',E,None),('clear 1.0',C,None),('clear 1.5',C2,None),('all, one motif',E,'mclass'),('clear 1.0, one motif',C,'mclass'),('people clear',C[C.mclass=='anthropomorph'],None),('people all',E[E.mclass=='anthropomorph'],None)):
        T=table(q,st);r=rates(T,np.ones(n),wk);b=np.array([rates(T,rng.exponential(size=n),wk) for _ in range(200)]);lo,hi=np.nanpercentile(b,[2.5,97.5],0);d=b[:,0]-b[:,3];out[name]=dict(n=len(q),rate=r.tolist(),lo=lo.tolist(),hi=hi.tolist(),gap=[float(r[0]-r[3]),*map(float,np.nanpercentile(d,[2.5,97.5]))])
        print(f'{name:22s} n {len(q):5d} '+' | '.join(f'{N[i]} {100*r[i]:.1f} [{100*lo[i]:.1f}-{100*hi[i]:.1f}]' for i in range(4))+f' | site over other continent {100*(r[0]-r[3]):.1f} [{100*np.nanpercentile(d,2.5):.1f}-{100*np.nanpercentile(d,97.5):.1f}] | count {100*law_:.1f}',flush=True)
    json.dump(out,open('work/near.json','w'),indent=1)
