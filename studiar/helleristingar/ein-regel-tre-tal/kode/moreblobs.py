"""Many more random shapes, read as the carvings are, and under the cut 'no joint in doubt'. Shapes cut out of smoothed noise; nobody drew them."""
import sys,json,pickle;sys.path.insert(0,'work')
import numpy as np
from others import blobs
from final import TAU,S
from skel2 import Tree,body
from cubic import reading
from core import code,forms,tally,law,explained
from alpha import fit_alpha
from joblib import Parallel,delayed
def go(s,q,sig):
    o=[]
    for b in blobs(s,q,sig):
        try:
            f,m,share,*_=body(b,2)
            if share<.8: continue
            t=Tree(f);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];k=sum(t.deg(u)==1 for u in ks)
            if not 6<=k<=12: continue
            N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);o.append((k,reading(N,E,np.random.default_rng(s))[0],code(N,E,1.),code(N,E,1.5)))
        except Exception: pass
    return o
if __name__=='__main__':
    n,pr=int(sys.argv[1]),int(sys.argv[2]);J=[(s,q,12) for s in range(1000,1000+n) for q in (.45,.49)];R=sum(Parallel(pr,batch_size=20)(delayed(go)(*j) for j in J),[]);L={k:law(k,cubic=True) for k in range(6,13)};o={};pickle.dump(R,open('work/moreblobs.pkl','wb'));from mix import fw,mix
    for nm,s in (('all',R),('c1.0',[x for x in R if x[2]==x[1]]),('c1.5',[x for x in R if x[3]==x[1]])):
        O=tally([x[1] for x in s],[x[0] for x in s],6,12,True);o[nm]=dict(n=len(s),law=explained(O,L),alpha=fit_alpha(O),rows=fw(O),with_rows=explained(O,mix(fw(O))));print(nm,{a:round(b,3) for a,b in o[nm].items()})
    json.dump(o,open('work/moreblobs.json','w'),indent=1)
