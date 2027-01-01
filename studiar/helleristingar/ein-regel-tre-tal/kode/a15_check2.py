import sys;sys.path.insert(0,'work')
from a13_merged import *
from merged import sizes,autom
def close(A,which):
    """close up the chosen inner stretches all at once"""
    of={u:u for u in A}
    def top(u):
        while of[u]!=u: u=of[u]
        return u
    for u,v in which: of[top(v)]=top(u)
    B={}
    for u,v in stretches(A):
        a,b=top(u),top(v)
        if a!=b: B.setdefault(a,[]).append(b);B.setdefault(b,[]).append(a)
    return B
if __name__=='__main__':
    rng=np.random.default_rng(8);T={k:table(k) for k in range(4,17)}
    for pc in(.3,):
        k_=[];c_=[]
        for _ in range(12000):
            k=int(rng.integers(8,13));r=T[k][rng.choice(len(T[k]),p=[q['p'] for q in T[k]])];A=read(r['code']);inner=[(u,v) for u,v in stretches(A) if len(A[u])>1 and len(A[v])>1]
            k_.append(k);c_.append(canon(close(A,[e for e in inner if rng.random()<pc])))
        fit('closed at random, %.2f'%pc,*prep(k_,c_,np.arange(len(k_))),B=60)
    # exact, no sampling: all subsets of inner stretches of all count forms with 8 limbs, each with its weight
    from itertools import combinations
    from collections import defaultdict
    W=defaultdict(int)
    for t,w in ways(8).items():
        A=read(t);inner=[(u,v) for u,v in stretches(A) if len(A[u])>1 and len(A[v])>1]
        for r in range(len(inner)+1):
            for s in combinations(inner,r): W[canon(close(A,s))]+=w
    bad=0;by=defaultdict(set)
    for c,w in W.items(): A=read(c);by[sizes(A)].add(w*autom(A))
    print('8 limbs, exact: ways x |Aut| is one number within every set of joint sizes:',all(len(s)==1 for s in by.values()),'sets',len(by),'trees',len(W))
