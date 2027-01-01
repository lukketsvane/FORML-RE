"""Counting law: a form T with k tips can be built in k!/|Aut T| ways."""
import sys;sys.path.insert(0,'work')
import numpy as np
from math import factorial
from collections import Counter
from trees import level,parse,moves
from form import canon,depth
def split(c):
    out=[];d=0;s=0
    for i,ch in enumerate(c):
        d+=1 if ch=='(' else -1
        if d==0: out.append(c[s:i+1]);s=i+1
    return out
def raut(c):
    """automorphisms of a rooted tree given by its code"""
    ch=split(c[1:-1]);r=1
    for x,n in Counter(ch).items(): r*=raut(x)**n*factorial(n)
    return r
def aut(code):
    """automorphisms of the unrooted tree: rooted at its centre, doubled when the centre is an edge with equal halves"""
    A=parse(code);deg={u:len(v) for u,v in A.items()};n=len(A);L=[u for u in A if deg[u]==1];d=dict(deg)
    while n>2:
        n-=len(L);N=[]
        for u in L:
            d[u]=0
            for v in A[u]:
                if d[v]>0:
                    d[v]-=1
                    if d[v]==1:N.append(v)
        L=N
    f=lambda u,p:'('+''.join(sorted(f(v,u) for v in A[u] if v!=p))+')'
    if len(L)==1: return raut(f(L[0],None))
    a,b=f(L[0],L[1]),f(L[1],L[0]);return raut(a)*raut(b)*(2 if a==b else 1)
if __name__=='__main__':
    H={2:np.ones(1)}
    for k in range(2,11):
        LV=level(k);C=sorted(LV,key=LV.get);W=np.array([factorial(k)//aut(c) for c in C],float)
        if k>2:
            q=np.zeros(len(LV))
            for c,i in level(k-1).items():
                for _,_,t in moves(c): q[LV[t]]+=H[k-1][i]
            H[k]=q
        print(k,len(C),'ways',int(W.sum()),'| equals grammar count:',bool(np.all(H[k]==W)))
    import pandas as pd
    D=pd.read_parquet('work/T.parquet');E=D[(D.share>=.8)&~D.media_type.isin(['rubbing_frottage','rti_3d'])]
    for k in (4,5,6,7):
        LV=level(k);C=sorted(LV,key=LV.get);W=np.array([factorial(k)/aut(c) for c in C]);W/=W.sum();s=E.c8[E.k8==k].value_counts(normalize=True);print('k',k,'n',(E.k8==k).sum());print('   law',W[np.argsort(-W)].round(3).tolist());print('   obs',[round(float(s.get(C[i],0)),3) for i in np.argsort(-W)])
