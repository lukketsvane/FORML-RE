"""Does taking one limb away recover the rule? Grow trees with lengths under each rule, read them the same way (limbs under 3.3% of the figure are not seen)."""
import sys;sys.path.insert(0,'work')
from base import *;from where import remove
def grow_tree(k,rule,med,sd,r):
    E={0:[0,1,1.]};n=2;j=1;T={0,1}
    while len(T)<k:
        K=list(E);l=np.array([E[e][2] for e in K]);w=l if rule=='length' else np.ones(len(K));e=K[r.choice(len(K),p=w/w.sum())];u,v,L=E.pop(e);x=r.uniform(.05,.95);q=n;t=n+1;n+=2
        for a,b,c in ((u,q,L*x),(q,v,L*(1-x)),(q,t,float(r.lognormal(np.log(med),sd)))): E[j]=[a,b,c];j+=1
        T.add(t)
    return E
def seen(E,thr):
    """drop unseen limbs, then join stretches"""
    A={}
    for u,v,l in E.values(): A.setdefault(u,{})[v]=l;A.setdefault(v,{})[u]=l
    while True:
        T=[(next(iter(A[u].values())),u) for u in A if len(A[u])==1]
        if len(T)<=3: break
        l,u=min(T)
        if l>=thr: break
        q=next(iter(A[u]));del A[u];del A[q][u]
        if len(A[q])==2:
            (a,x),(b,y)=A[q].items();del A[q];A[a].pop(q);A[b].pop(q);A[a][b]=A[b][a]=x+y
    return [(u,v,l) for u in A for v,l in A[u].items() if u<v]
if __name__=='__main__':
    r=np.random.default_rng(0);X=pd.read_parquet('work/D.parquet');K=X[usable(X)&~X.dup&(X.half==0)&X.k_t33.between(6,20)].k_t33.to_numpy()
    for med,sd in ((.2,.6),(.35,.6),(.12,.4)):
        for rule in ('stretch','length'):
            o=[];fo=[]
            for _ in range(2500):
                E=seen(grow_tree(int(r.choice(K)),rule,med,sd,r),.033);k=sum(1 for u in set(sum(([a,b] for a,b,_ in E),[])) if sum(u in (a,b) for a,b,_ in E)==1)
                if k>=6: o+=[x[:3] for x in remove(None,np.array(E))]
            m=np.mean(np.array(o,float),0);print(f'limb length {med} rule: equal per {rule:8s} on inner {m[0]:.3f} expected by count {m[1]:.3f} by length {m[2]:.3f}')
