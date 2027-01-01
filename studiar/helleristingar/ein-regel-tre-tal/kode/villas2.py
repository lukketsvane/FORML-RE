"""Palladio's eight villas on the 5 x 3 grid (identified by Stiny and Mitchell 1978b, figure 2) held up against the number of derivations of all 210 plans."""
import sys,json;sys.path.insert(0,'palladio')
from grammar import *
from math import log2
import numpy as np
m,n=2,3;D=derive(m,n)
V={'Badoer':[[(0,0)],[(1,0),(2,0)],[(0,1)],[(1,1)],[(0,2),(1,2)],[(2,1),(2,2)]],
   'Zeno':[[(0,0)],[(0,1),(0,2)],[(1,0)],[(1,1)],[(1,2),(2,2)],[(2,0),(2,1)]],
   'Malcontenta':[[(0,0)],[(0,1)],[(1,0)],[(0,2),(1,1),(1,2),(2,2)],[(2,0),(2,1)]],
   'Pisani':[[(0,0)],[(1,0)],[(2,0)],[(1,1)],[(0,1),(0,2),(1,2),(2,1),(2,2)]],
   'Emo':[[(0,0)],[(0,1),(0,2)],[(1,0)],[(1,1)],[(1,2)],[(2,0)],[(2,1),(2,2)]],
   'Sarraceno':[[(0,0),(1,0)],[(2,0)],[(1,1)],[(0,1),(0,2),(1,2)],[(2,1),(2,2)]],
   'Ragona':[[(0,0)],[(0,1),(0,2)],[(1,0),(1,1)],[(1,2)],[(2,0)],[(2,1),(2,2)]]}
V['Poiana']=V['Badoer'];NO={'Badoer':56,'Zeno':53,'Malcontenta':204,'Pisani':120,'Emo':11,'Sarraceno':135,'Ragona':49,'Poiana':56}
def canon(P): F=flip(P,n);return min((P,F),key=lambda z:sorted(map(sorted,z)))
def of(v): return canon(frozenset(frozenset(x) for x in V[v]))
twin=lambda P:flip(P,n)==P
wide=lambda P:any(all((r,c) in x for c in range(m+1)) for x in P for r in range(n))
deep=lambda P:sum((1 if any(c==m for _,c in x) else 2) for x in P if any(all((r,c) in x for r in range(n)) for c in range(m+1)))
L=defaultdict(list)
for P,(s,w,t) in D.items(): L[s].append((P,w,t))
def share(g,s,eq=False): return sum((1 if eq else w) for P,w,t in L[s] if g(P,t))/sum((1 if eq else w) for P,w,t in L[s])
def tail(ps,k):
    d=np.array([1.])
    for p in ps: d=np.convolve(d,[1-p,p])
    return float(d[k:].sum()),float(d[:k+1].sum())
if __name__=='__main__':
    S=[]
    for v in V:
        P=of(v);s,w,t=D[P];S.append(s);T=sum(x[1] for x in L[s]);print(f'{v:12s} no {NO[v]:3d} rules {s} kind {t} derivations {w:2d} of {T} ({100*w/T:.1f} of 100, equal {100/len(L[s]):.1f}), rank {1+sum(x[1]>w for x in L[s])} of {len(L[s])}, twin {twin(P)} wide {wide(P)} deep {deep(P)}')
    R={}
    for name,g in (('front as back',lambda P,t:twin(P)),('no room across the whole width',lambda P,t:not wide(P)),('no room through the whole depth',lambda P,t:deep(P)==0),('a central room that is not a rectangle',lambda P,t:t!='R')):
        k=sum(g(of(v),D[of(v)][2]) for v in V);o={}
        for eq in (False,True): ps=[share(g,s,eq) for s in S];up,dn=tail(ps,k);o['equal' if eq else 'count']=dict(expected=sum(ps),so_many_or_more=up,so_few_or_fewer=dn)
        R[name]=dict(found=int(k),**o);print(f"{name:40s} found {k} of 8 | count expects {o['count']['expected']:.2f}, chance of so many {o['count']['so_many_or_more']:.4f}, of so few {o['count']['so_few_or_fewer']:.4f} | equal expects {o['equal']['expected']:.2f}, {o['equal']['so_many_or_more']:.4f}")
    print('plans the same from front and back:',sum(twin(P) for P in D),'of',len(D),' by rules used',{s:(sum(twin(P) for P,_,_ in L[s]),len(L[s]),round(share(lambda P,t:twin(P),s),3)) for s in sorted(L)})
    rng=np.random.default_rng(3);N=200000;same=np.zeros(N,bool)
    for s in set(S):
        p=np.array([w for _,w,_ in L[s]],float);x=np.sort(rng.choice(len(p),size=(N,S.count(s)),p=p/p.sum()),1)
        if x.shape[1]>1: same|=(x[:,1:]==x[:,:-1]).any(1)
    print('chance that two of the eight share a plan %.3f'%same.mean());R['two alike']=float(same.mean())
    b=lambda s,w:-log2(w/sum(x[1] for x in L[s]));print('mean surprise %.2f bits'%np.mean([b(D[of(v)][0],D[of(v)][1]) for v in V]),'count expects %.2f'%np.mean([sum(w*b(s,w) for _,w,_ in L[s])/sum(w for _,w,_ in L[s]) for s in S]))
    json.dump(R,open('palladio/villas2.json','w'),indent=1)
