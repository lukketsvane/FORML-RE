"""As crowd.py, but the true tree of every simulated drawing is kept, so that what is read can be set against what was drawn."""
import sys,json,pickle;sys.path.insert(0,'work')
from crowd import *
from form import canon
class Known(Crowd):
    def __init__(s,r,al): super().__init__(r,al);assert len(s.E)==1;s.G=[(0,1)];s.n=2
    def add(s,tries=200):
        old=[id(e) for e in s.E]
        if not super().add(tries): return False
        j=(set(range(len(old)))-{old.index(id(e)) for e in s.E[:-3]}).pop();u,v=s.G.pop(j);n=s.n;s.n+=2;s.G+=[(u,n),(n,v),(n,n+1)];return True
    def true(s):
        A={}
        for u,v in s.G: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
        return canon(A)
def one(al,k,seed):
    for t in range(40):
        f=Known(np.random.default_rng([seed,t]),al)
        if all(f.add() for _ in range(k-2)): break
    else: return None
    try:
        t=Tree(body(draw(f),2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);return al,k,f.true(),sum(t.deg(u)==1 for u in ks),reading(N,E,np.random.default_rng(seed))[0],code(N,E,1.),code(N,E,1.5),code(N,E,2.)
    except Exception: return None
if __name__=='__main__':
    n,pr=int(sys.argv[1]),int(sys.argv[2]);r=np.random.default_rng(12);J=[(al,int(k),int(r.integers(1e9))) for al in (.0,.2,.4,.5,.6,.8,.9) for k in r.choice([6,7,8,9,10,11],n,p=[.31,.23,.18,.12,.09,.07])];R=[x for x in Parallel(pr,batch_size=20)(delayed(one)(*j) for j in J) if x];pickle.dump(R,open('work/crowd3.pkl','wb'));print(len(R))
