"""Home or away. test.py 0|1. Fifty figures of the same kind from one ring of distance and fifty from another stand before a figure; which ring holds the one most like it? Half of the time would be luck. Prints three predictions; writes nothing."""
import sys,os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ.setdefault(v,'1')
sys.path.insert(0,'work');sys.path.insert(0,'deep/twins')
from likeness import *
from deep import also_atlas
PEOPLE=['anthropomorph','hunter_warrior'];GOATS=['caprid'];HOME=(0,100);AWAY=(2000,20100);NEXT=(300,2000);OTHER=(8000,20100)
def once(X,Y,U):
    """False for the second of two tracings of one carving: likeness over .95 and less than 100 km apart"""
    k=np.ones(len(X),bool)
    for a in range(0,len(X),1000):
        s=np.maximum(X[a:a+1000]@X.T,X[a:a+1000]@Y.T);D=6371*np.arccos(np.clip(U[a:a+1000]@U.T,-1,1));I,J=np.where((s>.95)&(D<100))
        for i,j in zip(I+a,J):
            if i<j and k[i]: k[j]=False
    return k
def duel(e,X,Y,U,A,B,m=50,rep=20,other_book=False,seed=1):
    r=np.random.default_rng(seed);rk=pd.factorize(e.rock)[0];sr=pd.factorize(e.source)[0];W=np.full(len(e),np.nan)
    for a in range(0,len(e),1000):
        s=np.maximum(X[a:a+1000]@X.T,X[a:a+1000]@Y.T);D=6371*np.arccos(np.clip(U[a:a+1000]@U.T,-1,1))
        for i in range(len(s)):
            g=a+i;t=rk!=rk[g]
            if other_book: t=t&(sr!=sr[g])
            p=np.where(t&(D[i]>=A[0])&(D[i]<A[1]))[0];q=np.where(t&(D[i]>=B[0])&(D[i]<B[1]))[0]
            if min(len(p),len(q))>=m: W[g]=np.mean([s[i,r.choice(p,m,False)].max()>s[i,r.choice(q,m,False)].max() for _ in range(rep)])
    return W
def rocks(e,W,n=1000):
    """mean, and where nine of ten fall when whole rocks are drawn again"""
    z=np.isfinite(W);g=pd.DataFrame(dict(b=e.rock.values[z],x=W[z],n=1.)).groupby('b').sum().values;r=np.random.default_rng(0);v=[(lambda t:t[0]/t[1])(g[r.integers(0,len(g),len(g))].sum(0)) for _ in range(n)];return np.nanmean(W),*np.percentile(v,[5,95]),int(z.sum()),len(g)
def load(h,kinds,d=None):
    d=table(h) if d is None else d;e=d[d.mclass.isin(kinds)].reset_index(drop=True);M=masks(e.id);X,Y,U=feat(M),feat(M[:,:,::-1]),xyz(e);k=once(X,Y,U);return e[k].reset_index(drop=True),X[k],Y[k],U[k],int((~k).sum())
if __name__=='__main__':
    h=int(sys.argv[1]);also_atlas();d=table(h);say=lambda n,x,ok:print(f'{n}: {x[0]:.3f} ({x[1]:.3f} to {x[2]:.3f}; {x[3]} figures, {x[4]} rocks) {"held" if ok else "fell"}',flush=True)
    e,X,Y,U,n=load(h,PEOPLE,d);print('people',len(e),'second tracings dropped',n)
    x=rocks(e,duel(e,X,Y,U,HOME,AWAY));say('1. People: the likest of fifty and fifty stands under 100 km and not beyond 2000 km, share between .57 and .70',x,.57<=x[0]<=.70)
    x=rocks(e,duel(e,X,Y,U,NEXT,OTHER));say('2. People: strangers from 300 to 2000 km against strangers from beyond 8000 km, share of the nearer between .42 and .58',x,.42<=x[0]<=.58)
    e,X,Y,U,n=load(h,GOATS,d);print('goats',len(e),'second tracings dropped',n);W=duel(e,X,Y,U,HOME,AWAY);am=(e.country=='AM').values;pk=(e.source=='manp-indus').values;a=rocks(e[am],W[am]);b=rocks(e[pk],W[pk])
    print(f'   Indus {b[0]:.3f} ({b[1]:.3f} to {b[2]:.3f}; {b[3]}), Armenia {a[0]:.3f} ({a[1]:.3f} to {a[2]:.3f}; {a[3]})');print(f'3. Goats: home wins more often on the upper Indus than in Armenia, by .12 or more: {b[0]-a[0]:.3f} {"held" if b[0]-a[0]>=.12 else "fell"}')
