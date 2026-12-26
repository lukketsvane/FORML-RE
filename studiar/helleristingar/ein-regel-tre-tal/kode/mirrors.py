"""Mirrors: places in a figure where two branches that are alike meet, so that they can change places. Every mirror halves the ways to draw the form; three alike round one point cut them to a sixth."""
import sys;sys.path.insert(0,'work')
import numpy as np
from math import factorial
from trees import parse
def dfact(k): return int(np.prod([float(j) for j in range(1,2*k-4,2)]))
def middle(A):
    D={u:len(A[u]) for u in A};L=[u for u in A if D[u]==1];R=set(A)
    while len(R)>2:
        N=[]
        for u in L:
            R.discard(u)
            for v in A[u]:
                if v in R:
                    D[v]-=1
                    if D[v]==1: N.append(v)
        L=N
    return sorted(R)
def branch(A,u,p): return '('+''.join(sorted(branch(A,v,u) for v in A[u] if v!=p))+')'
def mirrors(code):
    """places with a mirror, as joints or as the stretch in the middle; and the place where three alike meet, if there is one"""
    A=parse(code) if isinstance(code,str) else code;c=middle(A);M=[];T=[]
    def go(u,p):
        s=[branch(A,v,u) for v in A[u] if v!=p]
        if len(s)==3 and len(set(s))==1: T.append(u)
        elif len(s)>1 and len(set(s))<len(s): M.append(u)
        for v in A[u]:
            if v!=p: go(v,u)
    if len(c)==2:
        a,b=c;go(a,b);go(b,a)
        if branch(A,a,b)==branch(A,b,a): M.append((a,b))
    else: go(c[0],None)
    return M,T
def ways(code,k): M,T=mirrors(code);return factorial(k)/2**len(M)/6**len(T)
def many(code): M,T=mirrors(code);return len(M)+np.log2(6)*len(T)
if __name__=='__main__':
    from core import forms,law;n=0;worst=0;least={}
    for k in range(4,17):
        F=forms(k,True);L=law(k,cubic=True);w=np.array([ways(c,k)/dfact(k) for c in F]);n+=len(F);worst=max(worst,abs(w-L).max());m=np.array([many(c) for c in F]);least[k]=(float(m.min()),int((m<m.min()+.1).sum()))
    print(n,'forms; the count is what the mirrors leave, largest error',worst,'| fewest mirrors, and how many forms have so few:',least)
    print('eight limbs:',[(len(mirrors(c)[0]),round(100*ways(c,8)/dfact(8),1)) for c in forms(8,True)])
