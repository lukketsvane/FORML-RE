"""Room layouts of Stiny and Mitchell (1978): mirror-symmetric partitions of a (2m+1) x n grid into rectangles, with at most one central room shaped like an I, a T or a cross.
Checked against their table 1. A plan is a tuple of rooms on the left half and the axis (columns 0..m, m = axis)."""
import sys
from functools import lru_cache
def rects(m,n):
    R=[]
    for c0 in range(m+1):
        for c1 in range(c0,m+1):
            for r0 in range(n):
                for r1 in range(r0,n): R.append((frozenset((r,c) for r in range(r0,r1+1) for c in range(c0,c1+1)),c1==m,'R'))
    return R
def central_shapes(m,n):
    """T, I and cross, given on the half plan: a stack of central rectangles of changing width"""
    S=[]
    def block(r0,r1,w): return frozenset((r,c) for r in range(r0,r1+1) for c in range(m-w,m+1))   # w = half width, 0 = one cell
    for a in range(n):
        for b in range(a,n):                       # first block rows a..b
            for c in range(b+1,n):                 # second block rows b+1..c
                for w1 in range(m+1):
                    for w2 in range(m+1):
                        if w1!=w2: S.append((block(a,b,w1)|block(b+1,c,w2),True,'T'))
                        for d in range(c+1,n):     # third block rows c+1..d
                            for w3 in range(m+1):
                                if w1==w3 and w2<w1: S.append((block(a,b,w1)|block(b+1,c,w2)|block(c+1,d,w3),True,'I'))
                                if w1==w3 and w2>w1: S.append((block(a,b,w1)|block(b+1,c,w2)|block(c+1,d,w3),True,'+'))
    return S
def plans(m,n):
    cells=[(r,c) for r in range(n) for c in range(m+1)];R=rects(m,n);S=central_shapes(m,n);by={x:[] for x in cells}
    for room in R+S:
        by[min(room[0])].append(room)
    out=[]
    def go(free,rooms,special):
        if not free: out.append(tuple(rooms));return
        x=min(free)
        for room in by[x]:
            if room[2]!='R' and special: continue
            if room[0]<=free: go(free-room[0],rooms+[room],special or room[2]!='R')
    # the first free cell need not be the first cell of a T whose bar starts lower and further left, so shapes are placed first
    full=frozenset(cells)
    def tile(free,rooms):
        if not free: out.append(tuple(rooms));return
        x=min(free)
        for room in by[x]:
            if room[2]=='R' and room[0]<=free: tile(free-room[0],rooms+[room])
    tile(full,[])
    for s in S: tile(full-s[0],[s])
    return out
def irreducible(P,m,n):
    lab={}
    for i,(c,_,_) in enumerate(P):
        for x in c: lab[x]=i
    for r in range(n-1):
        if all(lab[(r,c)]==lab[(r+1,c)] for c in range(m+1)): return False
    for c in range(m):
        if all(lab[(r,c)]==lab[(r,c+1)] for r in range(n)): return False
    return True
def key(P,n):
    a=frozenset(c for c,_,_ in P);b=frozenset(frozenset((n-1-r,c) for r,c in x) for x in a);return min((sorted(map(sorted,a)),sorted(map(sorted,b))))
def catalogue(m,n):
    D={}
    for P in plans(m,n):
        if irreducible(P,m,n):
            k=str(key(P,n));t=next((t for _,_,t in P if t!='R'),'R');D.setdefault(k,(t,P))
    return D
if __name__=='__main__':
    want={(1,3):(12,1,6,1,20),(2,3):(119,5,78,8,210),(2,4):(1132,59,1039,136,2366),(3,3):(1114,31,780,65,1990)}
    for (m,n),w in want.items():
        D=catalogue(m,n);t=[v[0] for v in D.values()];got=(t.count('R'),t.count('I'),t.count('T'),t.count('+'),len(t));print(f'{2*m+1}x{n}',got,'table 1:',w,'OK' if got==w else 'differs',flush=True)
