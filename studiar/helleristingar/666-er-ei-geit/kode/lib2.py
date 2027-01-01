"""drawings as trees: parsing, all possible ones, features"""
from lib import *
import networkx as nx

def parse_(s):
    st=[];ch=[];root=None
    for c in s:
        if c=='(': st.append([])
        else:
            t=tuple(st.pop())
            if st: st[-1].append(t)
            else: return t
def A_(k): return graph(parse_(k))
T=pickle.load(open(S+'tal/trees.pkl','rb'))
from functools import lru_cache
def paths_mirror(k):
    """can the drawing be drawn with a mirror line: a path such that all that hangs beside it comes in equal pairs"""
    A=A_(k);n=len(A)
    sub={}
    def S(u,p): 
        if (u,p) not in sub: sub[u,p]='('+''.join(sorted(S(v,u) for v in A[u] if v!=p))+')'
        return sub[u,p]
    G=nx.Graph([(u,v) for u in A for v in A[u]])
    def odd(u,ex): # neighbours of u not on the axis: must pair up
        c=collections.Counter(S(v,u) for v in A[u] if v not in ex);return all(x%2==0 for x in c.values())
    if n==1: return True
    for a in A:
        for b,p in nx.single_source_shortest_path(G,a).items():
            if b<a: continue
            if all(odd(u,set(p)) for u in p): return True
    # mirror line across the middle of a line: both halves equal
    for u,v in G.edges:
        if S(u,v)==S(v,u): return True
    return False
def aut(k):
    """how many ways the drawing falls on itself: product over joints of factorials of equal branches, held at the middle"""
    t=parse_(k)
    from math import factorial as F
    def go(t):
        r=1
        for _,m in collections.Counter(t).items(): r*=F(m)
        for c in t: r*=go(c)
        return r
    return go(t)
def feat(k):
    A=A_(k);G=nx.Graph([(u,v) for u in A for v in A[u]]);dg=[len(A[u]) for u in A]
    J=[u for u in A if len(A[u])>2]
    # bends on each arm between joints/ends
    arms=[]
    for u in A:
        if len(A[u])==2: continue
        for v in A[u]:
            b=0;p,q=u,v
            while len(A[q])==2: b+=1;p,q=q,[w for w in A[q] if w!=p][0]
            if u<q or (u==q): arms.append(b)
    return dict(lines=len(A)-1,ends=dg.count(1),joints=len(J),bends=dg.count(2),maxdeg=max(dg),mostbent=max(arms) if arms else 0,diam=nx.diameter(G))

def name_of(k): return name(A_(k))[0]
AR=(DD.source.str.startswith('archive:')|DD.source.isin(['mallery-1886-1893','illustrations'])|DD.title.astype(str).str.contains('Archivi')).values
