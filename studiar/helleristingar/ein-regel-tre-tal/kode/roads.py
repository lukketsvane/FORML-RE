"""Exact checks, in fractions, of what leaves the count as it is: adding a limb anywhere, losing any limb, and copying with both. Then how fast a line of copies forgets its first form."""
import sys,json;sys.path.insert(0,'work')
from fractions import Fraction as F
from math import factorial,prod
import numpy as np
from core import forms,index
from form import canon
from trees import parse,norm
K=range(5,13);P={}
def norm2(A):
    A={u:list(v) for u,v in A.items()}
    for u in [u for u in A if len(A[u])==2]:
        a,b=A.pop(u);A[a][A[a].index(u)]=b;A[b][A[b].index(u)]=a
    return canon(A)
def add(c):
    """the form after one more limb, for each of the 2k-3 stretches"""
    A=parse(c);n=max(A)+1;o=[]
    for u in A:
        for v in A[u]:
            if u<v:
                B={x:list(y) for x,y in A.items()};B[u][B[u].index(v)]=n;B[v][B[v].index(u)]=n;B[n]=[u,v,n+1];B[n+1]=[n];o.append(canon(B))
    return o
def lose(c):
    """the form after one limb less, for each of the k limbs"""
    A=parse(c);o=[]
    for t in [u for u in A if len(A[u])==1]:
        B={x:list(y) for x,y in A.items() if x!=t};u=A[t][0];B[u].remove(t);o.append(norm2(B))
    return o
ix={k:index(k,True) for k in range(4,14)};f={k:forms(k,True) for k in range(4,14)}
P[4]=[F(1)]
for k in range(5,14):
    p=[F(0)]*len(f[k])
    for i,c in enumerate(f[k-1]):
        o=add(c);assert len(o)==2*(k-1)-3
        for t in o: p[ix[k][t]]+=P[k-1][i]/len(o)
    P[k]=p
D={k:prod(range(1,2*k-4,2)) for k in range(4,14)}
print('ways to draw a figure limb by limb',{k:D[k] for k in D})
for k in range(5,14):
    q=[F(0)]*len(f[k-1])
    for i,c in enumerate(f[k]):
        for t in lose(c): q[ix[k-1][t]]+=P[k][i]/k
    print(k,'forms',len(f[k]),'| after losing one limb the shares are the count for',k-1,':',q==P[k-1],'| rarest and commonest in ways:',min(int(x*D[k]) for x in P[k]),max(int(x*D[k]) for x in P[k]),'| ratio',max(P[k])/min(P[k]))
# copying: each copy loses one limb by lot and gains one on any stretch, in that order
U={k:np.array([[0.]*len(f[k+1])]*len(f[k])) for k in range(4,13)};L={k:np.array([[0.]*len(f[k-1])]*len(f[k])) for k in range(5,14)}
for k in range(4,13):
    for i,c in enumerate(f[k]):
        for t in add(c): U[k][i,ix[k+1][t]]+=1/(2*k-3)
for k in range(5,14):
    for i,c in enumerate(f[k]):
        for t in lose(c): L[k][i,ix[k-1][t]]+=1/k
np.set_printoptions(precision=3,suppress=True,linewidth=200);out={}
for k in range(6,13):
    M=L[k]@U[k-1];p=np.array([float(x) for x in P[k]]);assert abs(p@M-p).max()<1e-12;e=np.sort(abs(np.linalg.eigvals(M)))[::-1]
    # same form as the first after n changes of one limb (a pair of steps is two changes), started at random by the count
    S=[];A=np.eye(len(p))
    for n in range(0,200): S.append(float((p*np.diag(A)).sum()));A=A@M
    s0=float((p**2).sum());S=np.array(S);half=next(n for n in range(200) if S[n]-s0<=(1-s0)/2);tenth=next(n for n in range(200) if S[n]-s0<=.1*(1-s0));wc=np.eye(len(p));w=next(n for n in range(400) if .5*abs(np.linalg.matrix_power(M,n)-p).sum(1).max()<.05)
    print(k,'second eigenvalue',round(e[1],3),'same form by chance',round(s0,3),'after 2,4,..16 changes',S[1:9].round(3),'| excess halved after',2*half,'changes, a tenth left after',2*tenth,'| worst start within .05 of the count after',2*w);out[k]=dict(chance=s0,same=S[:40].tolist(),half=2*half,tenth=2*tenth,worst=2*w)
json.dump(out,open('work/roads.json','w'),indent=1)
