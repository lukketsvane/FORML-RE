"""All homeomorphically irreducible trees with k tips, and the growth grammar between them."""
import sys;sys.path.insert(0,'work')
from form import canon,depth
import numpy as np
from functools import lru_cache
def parse(code):
    A={};st=[];n=0
    if code=='.': return A
    for ch in code:
        if ch=='(':
            A[n]=[]
            if st: A[n].append(st[-1]);A[st[-1]].append(n)
            st.append(n);n+=1
        else: st.pop()
    return A
LINE='(())'
def norm(A):
    A={u:list(v) for u,v in A.items()}
    for u in [u for u in A if len(A[u])==2]:
        a,b=A.pop(u);A[a][A[a].index(u)]=b;A[b][A[b].index(u)]=a
    return canon(A)
def moves(code):
    """Every way to add one limb: (kind, degree/edge class, resulting code)."""
    A=parse(code);out=[];n=max(A)+1
    for u in A:
        for v in A[u]:
            if u<v:
                B={x:list(y) for x,y in A.items()};B[u][B[u].index(v)]=n;B[v][B[v].index(u)]=n;B[n]=[u,v,n+1];B[n+1]=[n]
                tips=(len(A[u])==1)+(len(A[v])==1);out.append(('edge',tips,canon(B)))
        if len(A[u])>2:
            B={x:list(y) for x,y in A.items()};B[u].append(n);B[n]=[u];out.append(('node',len(A[u]),canon(B)))
    return out
@lru_cache(None)
def level(k):
    """dict code -> index for all types with k tips, built by the grammar itself."""
    if k==2: return {canon(parse(LINE)):0}
    S=set()
    for c in level(k-1):
        for _,_,t in moves(c): S.add(t)
    return {c:i for i,c in enumerate(sorted(S,key=lambda c:(depth(parse(c)),len(c),c)))}
if __name__=='__main__':
    for k in range(2,13):
        L=level(k);D=[depth(parse(c)) for c in L];print(k,len(L),'depth',{d:D.count(d) for d in sorted(set(D))})
