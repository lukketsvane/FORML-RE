"""From scratch: trees with three-branched joints, exact counts by growth, mirrors. No project code used."""
from functools import lru_cache
from math import factorial,log2
from collections import Counter
def read(code):
    """nested brackets -> adjacency lists; '()' is a tip"""
    A=[];st=[]
    for ch in code:
        if ch=='(':
            A.append([]);n=len(A)-1
            if st: A[n].append(st[-1]);A[st[-1]].append(n)
            st.append(n)
        else: st.pop()
    return {i:v for i,v in enumerate(A)}
def middle(A):
    """the middle point (one node) or the middle stretch (two nodes) of the longest path, by peeling"""
    d={u:len(v) for u,v in A.items()};L=[u for u in A if d[u]<=1];left=len(A);gone=set()
    while left>2:
        left-=len(L);N=[]
        for u in L:
            gone.add(u)
            for v in A[u]:
                if v not in gone:
                    d[v]-=1
                    if d[v]==1: N.append(v)
        L=N
    return L
def down(A,u,p):
    """rooted branch as a sorted nested string"""
    return '('+''.join(sorted(down(A,v,u) for v in A[u] if v!=p))+')'
def canon(A):
    return min(down(A,u,None) for u in middle(A))
def add(A,u,v):
    """a new limb on the stretch u-v"""
    B={x:list(y) for x,y in A.items()};n=max(B)+1;B[u][B[u].index(v)]=n;B[v][B[v].index(u)]=n;B[n]=[u,v,n+1];B[n+1]=[n];return B
def stretches(A): return [(u,v) for u in A for v in A[u] if u<v]
def pairs(A): return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
def mirrors(A):
    """dict: pair = joints with two tips outside; joint = other joints with two alike outer branches; half = middle stretch with alike halves;
    mid = middle joint with exactly two alike branches; trip = middle joint with three alike branches"""
    c=Counter();M=middle(A)
    def walk(u,p):
        ch=[v for v in A[u] if v!=p]
        if len(ch)==2:
            a,b=down(A,ch[0],u),down(A,ch[1],u)
            if a==b: c['pair' if a=='()' else 'joint']+=1
        for v in ch: walk(v,u)
    if len(M)==2:
        a,b=M
        if down(A,a,b)==down(A,b,a): c['half']+=1
        walk(a,b);walk(b,a)
    else:
        u=M[0];n=Counter(down(A,v,u) for v in A[u]);t=max(n.values())
        if t==3: c['trip']+=1
        elif t==2: c['mid']+=1
        for v in A[u]: walk(v,u)
    return c
def nmir(c): return c['pair']+c['joint']+c['half']+c['mid']
@lru_cache(None)
def ways(k):
    """form -> number of growth histories (exact integers), grown limb by limb from a line"""
    if k==2: return {'(())':1}
    o=Counter()
    for t,w in ways(k-1).items():
        A=read(t)
        for u,v in stretches(A): o[canon(add(A,u,v))]+=w
    return dict(o)
def dfact(n): return 1 if n<=0 else n*dfact(n-2)
@lru_cache(None)
def table(k):
    """list of rows for all forms with k limbs: code, ways, pairs, mirrors, triplets, size (mirrors with triplet as log2 6), parts"""
    R=[]
    for t,w in ways(k).items():
        A=read(t);c=mirrors(A);R.append(dict(k=k,code=t,ways=w,p=w/dfact(2*k-5),pairs=pairs(A),mir=nmir(c),trip=c['trip'],size=nmir(c)+c['trip']*log2(6),row=pairs(A)==2,**{'n_'+x:c[x] for x in('pair','joint','half','mid','trip')}))
    return sorted(R,key=lambda r:(-r['ways'],r['code']))
