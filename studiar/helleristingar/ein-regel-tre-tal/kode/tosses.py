"""How much a reason decides, in tosses of a coin for each thing made: the mean of log2 P(form | the kind's own rules) / P(form | the count), over clear figures with six to twelve limbs. The rules' shares are learnt from other sites, words or things (ten parts), so nothing is gained by fitting. For chairs the two forms with six limbs; for the villas the second rule of Stiny and Gips."""
import sys,json;sys.path.insert(0,'work')
from triangle import *
def gain(q,by,rng,parts=10):
    q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].reset_index(drop=True);g=q.groupby(by).ngroup().to_numpy() if by else np.arange(len(q));u=rng.permutation(g.max()+1)%parts;h=u[g];x=np.zeros(len(q));C=np.array([0,1.,0])
    for j in range(parts):
        if not (h==j).any(): continue
        s=np.clip(best(tab(q[h!=j]))[0],0,1);s=.995*s+.005/3
        for i in np.nonzero(h==j)[0]: k=int(q.k_t33[i]);t=tab(q.iloc[[i]])[k];a=int(np.argmax(t));x[i]=np.log2((s@B3[k])[a]/(C@B3[k])[a])
    return q,g,x
def one(n,q,by,seed=9):
    rng=np.random.default_rng(seed);q,g,x=gain(q,by,rng);I=list(pd.Series(range(len(g))).groupby(g).apply(list));b=[x[np.concatenate([I[j] for j in rng.integers(len(I),size=len(I))]).astype(int)].mean() for _ in range(1000)]
    return n,dict(n=len(q),tosses=float(x.mean()),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),by_limbs={int(k):(int((q.k_t33==k).sum()),round(float(x[q.k_t33==k].mean()),2)) for k in sorted(q.k_t33.unique())})
if __name__=='__main__':
    J=[j for j in jobs() if j[0] in ('all','people','painted','four-legged','goats','ships','geometric','mammals','other animals','blots','sketches','signs','chairs')];R=dict(Parallel(4)(delayed(one)(*j) for j in J))
    # chairs with six limbs: 14 of 26 in three pairs, where the count has one in seven
    a,b,p=14,12,1/7;f=lambda a,b:(lambda s:s*np.log2(s/p)+(1-s)*np.log2((1-s)/(1-p)))(a/(a+b));rng=np.random.default_rng(1);z=[f(*(lambda m:(np.clip(m,.5,25.5),26-np.clip(m,.5,25.5)))(rng.binomial(26,14/26))) for _ in range(4000)];R['chairs with six']=dict(n=26,tosses=float(f(a,b)),lo=float(np.percentile(z,2.5)),hi=float(np.percentile(z,97.5)))
    V=json.load(open('palladio/provisos.json'));t=lambda r:(3*np.log2(1/V[r]['share']['3'])+5*np.log2(1/V[r]['share']['4']))/8;R['villas']=dict(n=8,rule2=float(t('rule 2')),rule1=float(t('rule 1')),both=float(t('both')))
    for k,v in R.items(): print(k,{a:(round(b,3) if isinstance(b,float) else b) for a,b in v.items()})
    json.dump(R,open('work/tosses.json','w'))
