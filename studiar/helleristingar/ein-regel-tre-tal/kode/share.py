"""Chance that two figures with equally many limbs have the same form, by how far apart they are, against the counting law."""
import sys;sys.path.insert(0,'work')
from base import *
LEV=['site','country','continent','world'];NAMES=['same site','same country, other site','same continent, other country','other continent']
def pairs(e,keys):
    """per relation: (pairs, pairs with the same form). e has one k. Relations are nested, so each is the difference between two levels"""
    out=[]
    for g in keys:
        n=e.groupby(g).size() if g is not None else pd.Series([len(e)]);m=e.groupby([g,'f'] if g is not None else 'f').size();out.append((float((n*(n-1)).sum())/2,float((m*(m-1)).sum())/2))
    r=[out[0]]
    for a,b in zip(out[:-1],out[1:]): r.append((b[0]-a[0],b[1]-a[1]))
    return np.array(r)
def coincide(E,wk=None,strata=None,ks=range(6,13)):
    """rate of same form per relation, averaged over k with fixed weights, next to what the law expects"""
    E=E[E.k_t33.isin(ks)];wk=(E.k_t33.value_counts(normalize=True).reindex(ks).fillna(0) if wk is None else wk);e=pd.DataFrame(dict(f=E.cub_t33,k=E.k_t33,s=E.sitekey,c=E.country,o=E.continent));obs=np.zeros((len(ks),4));num=np.zeros((len(ks),4))
    for i,k in enumerate(ks):
        P=np.zeros((4,2));q=e[e.k==k];S=[q] if strata is None else [q[E.loc[q.index,strata]==z] for z in E[strata].unique()]
        for x in S:
            if len(x)>1: P+=pairs(x,['s','c','o',None])
        obs[i]=P[:,1]/np.maximum(P[:,0],1);num[i]=P[:,0]
    law_=np.array([(LAW[k]**2).sum() for k in ks]);w=wk.to_numpy();return (obs*w[:,None]).sum(0)/w.sum(),(law_*w).sum()/w.sum(),num.sum(0)
if __name__=='__main__':
    rng=np.random.default_rng(5);D=pd.read_parquet('work/D.parquet');D['sitekey']=D.source+'|'+D.site.fillna('?');E=D[usable(D)&~D.dup&(D.half==0)].reset_index(drop=True)
    r,l,n=coincide(E);print('all subjects',dict(zip(NAMES,r.round(3))),'law',round(l,3),'pairs',n.astype(int).tolist())
    r,l,n=coincide(E,strata='mclass');print('within motif class',dict(zip(NAMES,r.round(3))),'law',round(l,3),n.astype(int).tolist())
    for f in ('animal','human','vessel'): r,l,n=coincide(E[E.family==f]);print(f,dict(zip(NAMES,r.round(3))),'law',round(l,3),n.astype(int).tolist())
    from place import info,share
    X=E[E.k_t33.between(6,12)];Q=X[X.groupby('sitekey').cub_t33.transform('size')>=2]
    for g in ('continent','country','source','sitekey','mclass','family'):
        m,s,H=info(X.cub_t33,X[g],rng,10,strata=X.k_t33);print(f'form given k, told {g:10s}: {m:.3f} bits (sd {s:.3f}) of {H-(-(X.k_t33.value_counts(normalize=True)*np.log2(X.k_t33.value_counts(normalize=True))).sum()):.2f}; share of variance in log tips {share(np.log(E.k_t33),E[g]):.3f}')
