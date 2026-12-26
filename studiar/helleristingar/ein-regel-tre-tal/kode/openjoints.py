"""Leave every crowded joint open. A figure is then a tree with joints of any degree, and no program has chosen an order.
If the figure follows a law over fully split forms, and which stretches are too short to see does not depend on the form, the law also fixes the shares of the open forms, for each number of limbs k and of visible inner stretches m."""
import sys;sys.path.insert(0,'work')
from base import *
from functools import lru_cache
from itertools import combinations
from collections import Counter
from math import comb
from trees import parse
from form import canon
@lru_cache(None)
def fold(code):
    """for one fully split form: how often each open form comes up when j of its inner stretches are closed, every choice once"""
    A=parse(code);I=[(u,v) for u in A for v in A[u] if u<v and len(A[u])>2 and len(A[v])>2];out={}
    for j in range(len(I)+1):
        c=Counter()
        for S in combinations(I,j):
            f={u:u for u in A}
            def r(x):
                while f[x]!=x: x=f[x]
                return x
            for u,v in S: f[r(u)]=r(v)
            B={}
            for u in A:
                for v in A[u]:
                    a,b=r(u),r(v)
                    if a!=b: B.setdefault(a,[]).append(b)
            c[canon(B)]+=1
        out[len(I)-j]=c
    return out
@lru_cache(None)
def table(k):
    """for each m: list of open forms and matrix (fully split forms x open forms) of chances"""
    F=forms(k,True);T={}
    for m in range(k-2):
        names=sorted({s for f in F for s in fold(f)[m]});ix={s:i for i,s in enumerate(names)};M=np.zeros((len(F),len(names)))
        for a,f in enumerate(F):
            for s,n in fold(f)[m].items(): M[a,ix[s]]=n/comb(k-3,k-3-m)
        T[m]=(names,ix,M)
    return T
def inner(code):
    """number of stretches between joints"""
    A=parse(code);return sum(len(v)>2 for v in A.values())-1
def seen(E,c,lo=6,hi=12):
    """counts of open forms by (k, m)"""
    O={}
    for k,q in E[E.k_t33.between(lo,hi)].groupby('k_t33'):
        k=int(k);T=table(k)
        for s,n in q[c].value_counts().items():
            m=inner(s)
            if m<0 or m not in T or s not in T[m][1]: continue
            O.setdefault((k,m),np.zeros(len(T[m][0])))[T[m][1][s]]+=n
    return {a:o for a,o in O.items() if len(o)>1}
def chances(P): return {(k,m):np.asarray(P[k])@table(k)[m][2] for k in range(6,13) for m in range(k-2)}
if __name__=='__main__':
    # the closed formula: k!/|Aut S| times the product over joints of (2d-5)!!
    from law import aut
    from math import factorial,prod
    dd=lambda n:prod(range(1,n+1,2)) if n>0 else 1
    C=chances(LAW)
    for k in (6,8,10):
        for m in range(1,k-2):
            q=np.array([factorial(k)/aut(s)*prod(dd(2*len(v)-5) for v in parse(s).values() if len(v)>2) for s in table(k)[m][0]]);assert abs(q/q.sum()-C[(k,m)]).max()<1e-12
    print('closed formula agrees; open forms in all',sum(len(table(k)[m][0]) for k in range(6,13) for m in range(k-2)))
