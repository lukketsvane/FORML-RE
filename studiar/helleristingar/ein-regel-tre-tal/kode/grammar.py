"""Stiny and Mitchell's rules for the room layout, as printed (1978a, figure 7), and the number of derivations of every plan.
12 a central room joins its two neighbours; 13 two rooms side by side, on both sides of the axis; 14 two central rooms, one behind the other; 15 the same off the axis, on both sides;
16 an I from three central rooms, 17 a T from two, 18 a cross from three, 19 nothing more. One of the last four ends the derivation, since each of them changes the label from B to C."""
import sys;sys.path.insert(0,'palladio')
from plans import catalogue
from collections import defaultdict
def box(x):
    r=[a for a,_ in x];c=[b for _,b in x];return min(r),max(r),min(c),max(c)
def rect(x): a,b,c,d=box(x);return len(x)==(b-a+1)*(d-c+1)
def joins(P,m):
    """rules 12 to 15: two rooms of the half plan that share a whole side"""
    L=list(P)
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            u=L[i]|L[j]
            if len(u)==len(L[i])+len(L[j]) and rect(u): yield (P-{L[i],L[j]})|{u}
def closes(P,m):
    """rules 16 to 19"""
    yield P,'R'
    A=sorted((x for x in P if box(x)[3]==m),key=box);w=lambda x:m-box(x)[2]          # rooms on the axis, from one end to the other
    for i in range(len(A)-1):
        if w(A[i])!=w(A[i+1]): yield (P-{A[i],A[i+1]})|{A[i]|A[i+1]},'T'
        if i+2<len(A) and w(A[i])==w(A[i+2])!=w(A[i+1]): yield (P-set(A[i:i+3]))|{A[i]|A[i+1]|A[i+2]},'I' if w(A[i])>w(A[i+1]) else '+'
def flip(P,n): return frozenset(frozenset((n-1-r,c) for r,c in x) for x in P)
def irreducible(P,m,n):
    lab={y:i for i,x in enumerate(P) for y in x}
    return not any(all(lab[(r,c)]==lab[(r+1,c)] for c in range(m+1)) for r in range(n-1)) and not any(all(lab[(r,c)]==lab[(r,c+1)] for r in range(n)) for c in range(m))
def derive(m,n):
    """{plan: (rules used, derivations, kind)}; a plan and the same plan turned half round are one"""
    lev={frozenset(frozenset([(r,c)]) for r in range(n) for c in range(m+1)):1};s=0;out={}
    while lev:
        fin=defaultdict(int);kind={}
        for P,w in lev.items():
            for Q,t in closes(P,m): fin[Q]+=w;kind[Q]=t
        for Q,w in fin.items():
            if not irreducible(Q,m,n): continue
            F=flip(Q,n);k=min((Q,F),key=lambda z:sorted(map(sorted,z)))
            if k in out and out[k][0]!=s+1: raise SystemExit('one plan, two lengths')
            out[k]=(s+1,out.get(k,(0,0))[1]+w,kind[Q])
        nxt=defaultdict(int)
        for P,w in lev.items():
            for Q in joins(P,m): nxt[Q]+=w
        lev=nxt;s+=1
    return out
if __name__=='__main__':
    want={(1,3):(12,1,6,1,20),(2,3):(119,5,78,8,210),(2,4):(1132,59,1039,136,2366),(3,3):(1114,31,780,65,1990)}
    for (m,n),w in want.items():
        D=derive(m,n);t=[v[2] for v in D.values()];got=(t.count('R'),t.count('I'),t.count('T'),t.count('+'),len(t));print(f'{2*m+1}x{n}',got,'printed:',w,'OK' if got==w else 'DIFFERS',' derivations',sum(v[1] for v in D.values()))
    D=derive(2,3);by=defaultdict(list)
    for P,(s,w,t) in D.items(): by[s].append(w)
    for s,w in sorted(by.items()): print('  rules used',s,' plans',len(w),' derivations',sum(w),' fewest',min(w),' most',max(w))
