"""As crowd3.py, but every body is as thick as a rock figure picked at random (as a reviewer of the first draft asked), and the true tree is kept."""
import sys,pickle;sys.path.insert(0,'work')
from crowd3 import *
from crowd import W
import pandas as pd
AL=(.0,.2,.35,.5,.65,.8,.9,1.)
def one4(al,k,seed,t2):
    for t in range(40):
        f=Known(np.random.default_rng([seed,t]),al);f.B=max(W,2*t2*1.12)
        if all(f.add() for _ in range(k-2)): break
    else: return None
    try:
        t=Tree(body(draw(f),2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);return al,k,f.true(),sum(t.deg(u)==1 for u in ks),reading(N,E,np.random.default_rng(seed))[0],code(N,E,1.),code(N,E,1.5),code(N,E,2.),float(N[:,3].max())/S,t2
    except Exception: return None
if __name__=='__main__':
    from base import usable
    n,pr=int(sys.argv[1]),int(sys.argv[2]);D=pd.read_parquet('work/D.parquet');K=D[usable(D)&~D.dup&D.k_t33.between(6,12)];T=K.maxr.to_numpy();r=np.random.default_rng(14);J=[(al,int(k),int(r.integers(1e9)),float(t)) for al in AL for k,t in zip(r.choice([5,6,7,8,9,10,11,12],n,p=[.10,.24,.20,.16,.12,.08,.06,.04]),r.choice(T,n))]
    R=[x for x in Parallel(pr,batch_size=20)(delayed(one4)(*j) for j in J) if x];pickle.dump(R,open('work/crowd4.pkl','wb'));print(len(R),'of',len(J));q=np.array([x[8] for x in R]);print('half-breadth read',np.percentile(q,[5,25,50,75,95]).round(3),'rock',np.percentile(T,[5,25,50,75,95]).round(3))
