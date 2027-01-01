"""Rub out every limb and tidy up. Exact check for 4-16 limbs; other laws; the same on rock."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
from mlib import *
from math import factorial,comb
from collections import defaultdict,Counter
import numpy as np,pandas as pd
def rub(A):
    """take away every tip, then every joint left with two branches"""
    tips=[u for u in A if len(A[u])==1];B={u:[v for v in A[u] if len(A[v])>1] for u in A if len(A[u])>1}
    for u in [u for u in B if len(B[u])==2]:
        a,b=B.pop(u);B[a][B[a].index(u)]=b;B[b][B[b].index(u)]=a
    return B
if __name__=='__main__':
    bad=0
    for n in range(4,17):
        acc=defaultdict(Counter)
        for t,w in ways(n).items():
            A=read(t);c=pairs(A);S=canon(rub(A));acc[c][S]+=w
        for c in acc:
            K=factorial(n)//(factorial(n-2*c)*2**c*factorial(c))*(factorial(n-4)//factorial(2*c-4))
            W=ways(c);ok=set(acc[c])==set(W) and all(acc[c][s]==W[s]*K for s in W);bad+=not ok
            if n in(12,16): print(n,'pairs',c,'forms left',len(acc[c]),'exact',ok,'share of figures %.4f'%(sum(acc[c].values())/dfact(2*n-5)))
        m=sum(c*sum(acc[c].values()) for c in acc)/dfact(2*n-5);assert abs(m-n*(n-1)/(2*(2*n-5)))<1e-12
        if n in(4,6,8,10,12,14,16): print('   limbs left of',n,'%.3f = share %.3f'%(m,m/n))
    print('cells that fail',bad);print('share left',{n:round((n-1)/(2*(2*n-5)),4) for n in(8,10,12,20,50,100,1000)})
    # do other laws leave the count behind?
    import pickle;M=pickle.load(open('work/map.pkl','rb'));T={k:table(k) for k in range(4,17)}
    def left(P,n):
        a=defaultdict(Counter)
        for p,r in zip(P,T[n]):
            A=read(r['code']);a[r['pairs']][canon(rub(A))]+=p
        return a
    for n in(12,14,16):
        a=left(M['Pw'][n],n)
        for c in sorted(a):
            if c>=6: s=sum(a[c].values());W=ways(c);t=dfact(2*c-5);print('w=.48 law, limbs',n,'left',c,'share %.4f'%s,'off the count by %.4f'%(sum(abs(a[c][x]/s-W[x]/t) for x in W)/2),'row %.4f count %.4f'%(max((a[c][x]/s for x in W if pairs(read(x))==2)),[r['p'] for r in table(c) if r['row']][0]))
