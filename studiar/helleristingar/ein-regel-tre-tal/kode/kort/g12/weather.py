"""Does it pull a crowd towards the count when limbs are only lost by lot, or only when some are won by lot too? Figures are grown with a fork that weighs w, then limbs are taken off by lot, or taken off and put back on any stretch."""
import numpy as np
r=np.random.default_rng(1)
def grow(k,w):
    # edges as pairs; limbs are nodes of degree one
    E=[(0,3),(1,3),(2,3)];n=4;L={0,1,2}
    while len(L)<k:
        deg={};adj={}
        for a,b in E: adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
        lone=lambda x:sum(y in L for y in adj[x])  # limbs at a joint
        W=[]
        for a,b in E:
            t=a if a in L else b if b in L else None
            if t is None: W.append(1.);continue
            j=b if t==a else a;W.append(w if lone(j)==1 else 1.)   # on a limb that sits alone at its joint: a new fork; on a limb of a fork: the fork moves out, no new one
        i=r.choice(len(E),p=np.array(W)/sum(W));a,b=E.pop(i);E+=[(a,n),(n,b),(n,n+1)];L.add(n+1);n+=2
    return E,L
def drop(E,L):
    x=r.choice(sorted(L));e=[f for f in E if x in f][0];j=e[0] if e[1]==x else e[1];F=[f for f in E if x not in f];o=[(f[0] if f[1]==j else f[1]) for f in F if j in f];return [f for f in F if j not in f]+[tuple(o)],L-{x}
def add(E,L):
    n=max(max(f) for f in E)+1;i=r.integers(len(E));a,b=E.pop(i);return E+[(a,n),(n,b),(n,n+1)],L|{n+1}
def forks(E,L):
    c={}
    for a,b in E:
        if a in L: c[b]=c.get(b,0)+1
        if b in L: c[a]=c.get(a,0)+1
    return sum(v==2 for v in c.values())
LINE={6:.8571,7:.6667,8:.4848}
for w in (0.,.11,.35):
    N=3000;print('a fork weighs',w)
    base=np.mean([forks(*grow(8,w))==2 for _ in range(N)]);print('   eight limbs, as made: rows %.2f (the count %.2f)'%(base,LINE[8]))
    a=[]
    for _ in range(N):
        t=grow(12,w)
        for _ in range(4): t=drop(*t)
        a.append(forks(*t)==2)
    print('   made with twelve, four lost by lot: %.2f'%np.mean(a));a=[]
    for m in (2,6):
        a=[]
        for _ in range(N):
            t=grow(8,w)
            for _ in range(m): t=drop(*t);t=add(*t)
            a.append(forks(*t)==2)
        print(f'   made with eight, {m} lost and won by lot: %.2f'%np.mean(a))
