"""If all limbs met in one point and the last pixels decided, which forms would be read? Every way of cutting a polygon with k corners into triangles is one plane reading of a star."""
import sys;sys.path.insert(0,'work')
import numpy as np
from core import forms,law,index
from form import canon
from functools import lru_cache
def cuts(i,j):
    """all triangulations of the polygon i..j as lists of triangles"""
    if j-i<2: return [()]
    return [a+b+((i,m,j),) for m in range(i+1,j) for a in cuts(i,m) for b in cuts(m,j)]
def tree(T,k):
    E={}
    for t,(a,b,c) in enumerate(T):
        for e in ((a,b),(b,c),(a,c)): E.setdefault(e,[]).append(k+t)
    A={}
    for (a,b),l in E.items():
        if len(l)==1: l=l+[a if b==a+1 else k-1]
        for u,v in (l,l[::-1]): A.setdefault(u,[]).append(v)
    return A
for k in range(6,11):
    ix=index(k,True);v=np.zeros(len(ix));C=cuts(0,k-1)
    for T in C: v[ix[canon(tree(T,k))]]+=1
    print(k,'plane readings',len(C),'largest difference from the count',abs(v/v.sum()-law(k,cubic=True)).max())
