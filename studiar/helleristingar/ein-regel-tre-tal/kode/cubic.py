"""Tolerance-free reading: the medial axis has triple joints. The few pixel-level four-way joints are split at random between the resolutions a plane drawing allows."""
import sys;sys.path.insert(0,'work')
import numpy as np
from form import canon,depth
def adjacency(E):
    A={}
    for u,v,_ in E: u,v=int(u),int(v);A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    return A
def cubic(N,E,rng):
    """adjacency with every joint triple. Neighbours are ordered by direction; an adjacent pair is split off until three remain."""
    A=adjacency(E);X={int(r[0]):r[1:3] for r in N};n=max(A)+1 if A else 0;split=0
    for u in list(A):
        if len(A[u])>3:
            o=sorted(A[u],key=lambda v:np.arctan2(*(X[v]-X[u])[::-1]))
            while len(o)>3:
                j=int(rng.integers(len(o)));a,b=o[j],o[(j+1)%len(o)];A[n]=[a,b,u];X[n]=X[u]
                for z in (a,b): A[z][A[z].index(u)]=n
                o=[n if z==a else z for z in o if z!=b];n+=1;split+=1
            A[u]=o
    return A,split
def forks(A):
    """pairs of tips that share a joint (cherries)"""
    return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
def reading(N,E,rng):
    if len(E)==0: return '.',0,0,0
    A,s=cubic(N,E,rng);k=sum(len(v)==1 for v in A.values())
    return canon(A),forks(A) if k>3 else 0,depth(A),s
