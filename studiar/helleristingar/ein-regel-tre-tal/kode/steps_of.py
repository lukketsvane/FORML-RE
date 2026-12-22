"""From every form, the forms one limb further on, with the number of stretches that lead there."""
import sys;sys.path.insert(0,'work')
from collections import Counter
from functools import lru_cache
from trees import parse
from form import canon
from core import forms,law,index
@lru_cache(None)
def onward(code):
    A=parse(code);n=max(A)+1;C=Counter()
    for u in A:
        for v in A[u]:
            if u<v:
                B={a:list(l) for a,l in A.items()};B[u].remove(v);B[v].remove(u);B[u].append(n);B[v].append(n);B[n]=[u,v,n+1];B[n+1]=[n];C[canon(B)]+=1
    return dict(C)
if __name__=='__main__':
    for k in range(4,12):
        F=forms(k,True);P=law(k,cubic=True);Q=[0.]*len(forms(k+1,True));ix=index(k+1,True)
        for f,p in zip(F,P):
            o=onward(f);assert sum(o.values())==2*k-3
            for g,m in o.items(): Q[ix[g]]+=p*m/(2*k-3)
        print(k+1,'largest difference from the count',max(abs(a-b) for a,b in zip(Q,law(k+1,cubic=True))))
        if k<8: print({i:{ix[g]:m for g,m in onward(f).items()} for i,f in enumerate(F)})
