"""every whole number is one drawing of straight lines that never close, held at one point.
1 is a dot. Together at one point = times. Hung on a line = the prime with that number (the n-th prime)."""
import numpy as np
from functools import lru_cache
N=2_000_000
def sieve(n):
    s=np.ones(n+1,bool);s[:2]=0
    for i in range(2,int(n**.5)+1):
        if s[i]: s[i*i::i]=0
    return np.flatnonzero(s)
PR=sieve(34_000_000);IDX={int(p):k+1 for k,p in enumerate(PR[:160000])}          # PR[n-1] is the n-th prime
def pi(p): return int(np.searchsorted(PR,p))+1
def factors(n):
    f=[];d=2
    while d*d<=n:
        while n%d==0: f.append(d);n//=d
        d+=1
    if n>1: f.append(n)
    return f
@lru_cache(None)
def tree(n):
    """the drawing with number n, as nested tuples: one entry for every line at the point you hold"""
    return tuple(sorted((tree(pi(p)) for p in factors(n)),key=key))
@lru_cache(None)
def size(t): return 1+sum(size(c) for c in t)
@lru_cache(None)
def key(t): return (size(t),str(t))
@lru_cache(None)
def number(t):
    r=1
    for c in t:
        k=number(c)
        if k is None or k>len(PR): return None                                     # too large to look up
        r*=int(PR[k-1])
    return r
def graph(t):
    A={0:[]};c=[0]
    def go(t,u):
        for s in t: c[0]+=1;v=c[0];A[v]=[u];A[u].append(v);go(s,v)
    go(t,0);return A
def held(A,u,p=None): return tuple(sorted((held(A,v,u) for v in A[u] if v!=p),key=key))
def free(A):
    """one name for the drawing wherever it is held: held at its middle"""
    if len(A)==1: return '()'
    n=len(A);best=None
    def sub(u,p):
        s=1;m=0
        for v in A[u]:
            if v!=p: k=sub(v,u);s+=k;m=max(m,k)
        w[u]=max(m,n-s);return s
    w={};sub(next(iter(A)),None);b=min(w.values())
    return min(enc(held(A,u)) for u in A if w[u]==b)
def enc(t): return '('+''.join(sorted((enc(c) for c in t),reverse=True))+')'
def name(A):
    """the lowest number, over all points it can be held at, and that point"""
    best=(None,None)
    for u in A:
        k=number(held(A,u))
        if k is not None and (best[0] is None or k<best[0]): best=(k,u)
    return best
if __name__=='__main__':
    assert len({tree(n) for n in range(1,20001)})==20000 and all(number(tree(n))==n for n in range(1,20001))
    print('1 to 20,000 there and back, no two alike')
    for n in (1,2,3,4,5,6,7,8,9,10,11,12,16,19,32,42,56,126,152,222,333,666,999,1332,2664,2026,2027): print(n,factors(n),enc(tree(n)),'lines',size(tree(n))-1,'lowest',name(graph(tree(n)))[0])
