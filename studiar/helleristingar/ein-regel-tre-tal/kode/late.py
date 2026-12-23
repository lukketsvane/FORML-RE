"""Numbers that the last round of checking asked for: what the number of limbs costs, what the count spares under itself, how much of any lopsided liking lies in the joints, steps with doubtful joints, living goats with doubtful joints left open, how drawings of known weight are read."""
import sys,json,pickle,glob;sys.path.insert(0,'work')
from joints import *
from weight import *
o={};D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)].copy()
KIND=['anthropomorph','geometric','quadruped_other','caprid','bronze_age_ship','deer','sun_wheel','stupa','weapon','hunter_warrior']
def limbs(a=20.,S=12):
    q=U[U.mclass.isin(KIND)];k=q.k_t33.values-6;g,_=pd.factorize(q.mclass);pl,_=pd.factorize(q.source.astype(str)+'|'+q.site.astype(str));R=[]
    for s in range(S):
        r=np.random.default_rng(s);f=r.permutation(pl.max()+1)[pl]%10;q0=np.zeros(len(k));q1=np.zeros(len(k))
        for t in range(10):
            tr=f!=t;te=~tr;p=np.bincount(k[tr],minlength=7)+.5;p=p/p.sum();T_=np.zeros((g.max()+1,7));np.add.at(T_,(g[tr],k[tr]),1);P=(T_+a*p)/(T_.sum(1,keepdims=True)+a);q0[te]=-np.log2(p[k[te]]);q1[te]=-np.log2(P[g[te],k[te]])
        R.append((100*q0.mean(),100*q1.mean()))
    x=np.array(R);return dict(n=len(q),cost=float(x[:,0].mean()),told=float(x[:,1].mean()),spared=float((x[:,0]-x[:,1]).mean()),lo=float((x[:,0]-x[:,1]).min()),hi=float((x[:,0]-x[:,1]).max()))
def own():
    q=U[U.mclass.isin(KIND)];k=q.k_t33.to_numpy();ix={(a,c):i for a in range(6,13) for i,c in enumerate(CODE[a])};pr=np.array([LAW[a][ix[a,c]] for a,c in zip(k,q.cub_t33)]);H={a:float(-(LAW[a]*np.log2(LAW[a])).sum()) for a in range(6,13)}
    return dict(equal=100*float(np.mean([np.log2(len(CODE[a])) for a in k])),count_on_rock=100*float(-np.log2(pr).mean()),count_on_itself=100*float(np.mean([H[a] for a in k])))
def zero(j,sig,B=600,seed=1):
    """deal a liking to every (open) form by lot; how much of the way from the count then lies in the joints"""
    x=np.bincount(j,minlength=LL.shape[1]).astype(float);r=np.random.default_rng(seed);S=[]
    for _ in range(B):
        a=b=0.
        for g,ix,c,p,_ in CLS:
            n=x[ix].sum()
            if n==0: continue
            q=p*np.exp(sig*r.normal(size=len(p)));q/=q.sum();J=np.bincount(c,weights=q);pj=np.bincount(c,weights=p);m=J>0;u=(J[m]*np.log(J[m]/pj[m])).sum();t=(q*np.log(q/p)).sum();a+=n*u;b+=n*(t-u)
        S.append(100*a/(a+b))
    return [round(float(v)) for v in np.percentile(S,[50,2.5,97.5])]
if __name__=='__main__':
    o['limbs']=limbs();print('number of limbs',o['limbs']);o['own']=own();print('questions',o['own'])
    E,M,C,S,Z=sets();c=E.catalogue
    for n,q in (('ships',E[c=='bronze_age_ship']),('goats',E[c=='caprid']),('all rock',E)):
        o['zero '+n]={s:zero(q.j.to_numpy(),s) for s in (.25,.5,1.)};print('a liking by lot,',n,o['zero '+n])
    json.dump(o,open('work/late.json','w'),indent=1)
