import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/twins')
from deep import *
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
e=pd.read_parquet('deep/twins/W0.parquet');z=np.load('deep/twins/graph0.npz');I,J,V,F=(z[x] for x in 'IJVF');N=len(e);BAN=set(json.load(open('deep/twins/ban.json'))) if os.path.exists('deep/twins/ban.json') else set()
def go(starts,ends,p,ban=()):
    b=np.zeros(N,bool);b[[i for i in range(N) if e.id[i] in BAN or i in ban]]=True;w=~b[I]&~b[J];c=(1-V[w])**p
    G=csr_matrix((np.r_[c,c],(np.r_[I[w],J[w]],np.r_[J[w],I[w]])),shape=(N,N))
    a=dict(((i,j),min(1e9,x)) for i,j,x in zip(I[w],J[w],c));G=csr_matrix(([x for x in a.values()],tuple(np.array(list(a)).T)),shape=(N,N))
    D,P,S=dijkstra(G,directed=False,indices=starts,return_predecessors=True,min_only=True);t=ends[np.argmin(D[ends])];o=[t]
    while P[o[-1]]>=0: o.append(P[o[-1]])
    return o[::-1],D[t]
def flips(o):
    m={};[m.__setitem__((i,j),(f,v)) for i,j,v,f in zip(I,J,V,F)];f=[False];s=[]
    for a,b in zip(o,o[1:]): g,v=m.get((a,b)) or m.get((b,a));f.append(f[-1]^bool(g));s.append(float(v))
    return f,s
