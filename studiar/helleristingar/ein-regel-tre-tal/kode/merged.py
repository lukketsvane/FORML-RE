"""Trees whose joints may have any number of branches (close joints merged). Under the count, with stretches closed up without regard to form, P(M | limbs, joint sizes) ~ 1/|Aut M|."""
import sys;sys.path.insert(0,'work')
from mlib import *
from math import factorial,log2
from collections import Counter,defaultdict
import numpy as np,pandas as pd
def autom(A):
    """number of ways the tree fits onto itself, any joint size"""
    M=middle(A)
    def f(u,p):
        r=1;c=Counter()
        for v in A[u]:
            if v!=p: a,s=f(v,u);r*=a;c[s]+=1
        for n in c.values(): r*=factorial(n)
        return r,'('+''.join(sorted(x for s,n in c.items() for x in [s]*n))+')'
    if len(M)==1: return f(M[0],None)[0]
    a,b=f(M[0],M[1]),f(M[1],M[0]);return a[0]*b[0]*(2 if a[1]==b[1] else 1)
def tippart(A):
    """the part of it that comes from limbs that sit on the same joint"""
    r=1
    for u in A: n=sum(len(A[v])==1 for v in A[u]);r*=factorial(n) if len(A[u])>1 else 1
    return r
def oneline(A):
    """all joints on one line"""
    J=[u for u in A if len(A[u])>1];return all(sum(len(A[v])>1 for v in A[u])<=2 for u in J)
def sizes(A): return tuple(sorted(len(v) for v in A.values() if len(v)>1))
def closeups(k):
    """every tree with k limbs and joints of three or more branches, by closing up inner stretches"""
    seen=set(ways(k));st=list(seen)
    while st:
        A=read(st.pop())
        for u,v in stretches(A):
            if len(A[u])>1 and len(A[v])>1:
                B={x:list(y) for x,y in A.items()};
                for w in B[v]:
                    if w!=u: B[w][B[w].index(v)]=u;B[u].append(w)
                B[u].remove(v);del B[v];c=canon(B)
                if c not in seen: seen.add(c);st.append(c)
    return sorted(seen)
if __name__=='__main__':
    import pickle,time;t0=time.time();O={}
    for k in range(6,13):
        L=closeups(k);O[k]=[]
        for c in L: A=read(c);a=autom(A);O[k].append(dict(code=c,sizes=sizes(A),size=log2(a),tips=log2(tippart(A)),line=oneline(A)))
        print(k,len(L),'cubic',sum(set(r['sizes'])=={3} for r in O[k]),'on one line',sum(r['line'] for r in O[k]),'%.0f s'%(time.time()-t0),flush=True)
    # check: |Aut| agrees with the mirror law for joints of three branches
    print('agree with mirrors',all(abs(r['size']-{q['code']:q['size'] for q in table(k)}[r['code']])<1e-9 for k in O for r in O[k] if set(r['sizes'])=={3}))
    pickle.dump(O,open('work/merged.pkl','wb'))
