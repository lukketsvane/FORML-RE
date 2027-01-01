"""Eleven villas by Palladio on three grids: eight on 5 x 3 (Stiny and Mitchell 1978b, figure 2), Angarano on 3 x 3 (figure 2a), Cornaro and Mocenigo on 5 x 4 (Stiny and Gips 1978, figure 4). For each of the three rules that Stiny and Gips read off the houses: the share of the ways that keep it, among plans with as many rules, and the chance that all the villas do."""
from villas2 import V,of
from provisos import rule1,rule2,rooms
from grammar import *
import numpy as np
f=lambda *x:frozenset(frozenset(y) for y in x)
W=[('Angarano',1,3,f([(0,0)],[(1,0)],[(2,0)],[(0,1)],[(1,1),(2,1)]))]+[(v,2,3,of(v)) for v in ('Malcontenta','Pisani','Emo','Badoer','Poiana','Zeno','Sarraceno','Ragona')]+[
   ('Cornaro',2,4,f([(0,0)],[(0,1),(0,2)],[(1,0)],[(2,0)],[(1,1),(1,2),(2,1),(2,2),(3,2)],[(3,0),(3,1)])),('Mocenigo',2,4,f([(0,0)],[(0,1)],[(0,2),(1,2),(2,2),(3,2)],[(1,0),(1,1)],[(2,0),(2,1)],[(3,0)],[(3,1)]))]
G={(m,n):derive(m,n) for m,n in ((1,3),(2,3),(2,4))}
def rule3(P,m,n):
    """no four cells that meet lie in rooms of one shape; a room that is turned or mirrored has another shape"""
    o={}
    for x in rooms(P,m,n):
        a=min(r for r,_ in x);b=min(c for _,c in x);s=frozenset((r-a,c-b) for r,c in x)
        for q in x: o[q]=s
    return not any(len({o[(r,c)],o[(r+1,c)],o[(r,c+1)],o[(r+1,c+1)]})==1 for r in range(n-1) for c in range(2*m))
RULES=(rule1,rule2,rule3)
def pool(P,m,n):
    """all plans on the same grid with as many rules, and in how many ways each is made"""
    A=G[(m,n)];Q=P if P in A else flip(P,n);return [(x,a[1]) for x,a in A.items() if a[0]==A[Q][0]],A[Q][1]
def many(p):
    d=np.array([1.])
    for x in p: d=np.convolve(d,[1-x,x])
    return d
if __name__=='__main__':
    print('plans',{f'{2*m+1}x{n}':len(A) for (m,n),A in G.items()});R={}
    for v,m,n,P in W:
        S,w=pool(P,m,n);T=sum(x for _,x in S);R[v]=[[sum(x for X,x in S if r(X,m,n))/T for r in RULES],[np.mean([r(X,m,n) for X,_ in S]) for r in RULES],[r(P,m,n) for r in RULES],-np.log2(w/T)];print(f'{v:12s} {2*m+1}x{n} | keeps {R[v][2]} | share of ways {np.round(R[v][0],2)} | of plans {np.round(R[v][1],2)} | {R[v][3]:.2f} tosses to say which plan')
    for t,K in (('eight',list(R)[1:9]),('nine',list(R)[:9]),('eleven',list(R))):
        print(t,'tosses needed for each villa %.2f'%np.mean([R[v][3] for v in K]))
        for i in range(3):
            p,q=[[R[v][j][i] for v in K] for j in (0,1)];k=sum(R[v][2][i] for v in K);a,b=many(p),many(q);print(f'  rule {i+1}: kept by {k}, the count expects {sum(p):.1f}; so many or more by the count 1 in {1/a[k:].sum():,.0f}, by equal plans 1 in {1/b[k:].sum():,.0f}; worth {-np.mean(np.log2(p)):.2f} tosses a villa')
    M=[(sum(x for X,x in S if flip(X,n)==X)/sum(x for _,x in S),np.mean([flip(X,n)==X for X,_ in S]),flip(P,n)==P) for v,m,n,P in W for S in [pool(P,m,n)[0]]]
    for t,K in (('eight',M[1:9]),('nine',M[:9]),('eleven',M)): k=sum(x[2] for x in K);print(f'{t}: the same from front and back {k}, the count expects {sum(x[0] for x in K):.1f}; so many or more by the count 1 in {1/many([x[0] for x in K])[k:].sum():,.0f}, by equal plans 1 in {1/many([x[1] for x in K])[k:].sum():,.0f}')
