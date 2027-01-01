"""The clean test. Compare only figures with the same limbs and the same joints (branches of each joint, limbs on each joint); ask how the joints are strung together.
Whatever makers think of pairs or bunches of limbs drops out; without a liking for symmetry a mirror costs exactly 1/2. Close joints are kept merged (c1.0), so opposite limbs stay in."""
import sys;sys.path.insert(0,'work')
import pickle,numpy as np,pandas as pd
from collections import defaultdict
from mlib import *
O=pickle.load(open('work/merged.pkl','rb'));KS=range(6,13)
def stock(A): return tuple(sorted((len(A[u]),sum(len(A[v])==1 for v in A[u])) for u in A if len(A[u])>1))
S0=defaultdict(list);KEY={}
for k in KS:
    for r in O[k]:
        s=(k,stock(read(r['code'])));KEY[(k,r['code'])]=(s,len(S0[s]));S0[s].append(r['size']-r['tips'])
ST={s:np.array(v) for s,v in S0.items() if max(v)-min(v)>1e-9};names=list(ST);pos={s:i for i,s in enumerate(names)}
CN={}
def cn(c):
    if c not in CN: CN[c]=canon(read(c))
    return CN[c]
def moments(v,th): l=v*th;l=l-l.max();p=np.exp(l);p/=p.sum();m=(p*v).sum();return m,(p*v*v).sum()-m*m
def prep(k,code,place):
    o=[(pos[q[0]],ST[q[0]][q[1]],p) for a,c,p in zip(k,code,place) for q in [KEY.get((a,cn(c)))] if q and q[0] in pos]
    o=pd.DataFrame(o,columns=['s','d','place']);g=pd.factorize(o.place)[0];N=np.zeros((g.max()+1,len(names)));V=np.zeros(g.max()+1);np.add.at(N,(g,o.s.values),1);np.add.at(V,g,o.d.values);return N,V
def solve(n,V,th=np.log(.5)):
    J=np.nonzero(n)[0]
    for _ in range(60):
        g=V;h=1e-9
        for j in J: m,v=moments(ST[names[j]],th);g-=n[j]*m;h+=n[j]*v
        d=float(np.clip(g/h,-1,1));th+=d
        if abs(d)<1e-8 or abs(th)>8: break
    return th
E0=np.array([moments(ST[s],np.log(.5))[0] for s in names])
def test(name,k,code,place,B=300,seed=5,quiet=False):
    N,V=prep(k,code,place);th=solve(N.sum(0),V.sum());rng=np.random.default_rng(seed);G=len(N);b=[];e=[];x=V-N@E0;n=N.sum(1)
    for _ in range(B): w=np.bincount(rng.integers(G,size=G),minlength=G).astype(float);b.append(np.exp(solve(w@N,w@V,th)));e.append((w@x)/(w@n))
    r=dict(name=name,m=np.exp(th),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),excess=x.sum()/n.sum(),elo=np.percentile(e,2.5),ehi=np.percentile(e,97.5),n=int(n.sum()),places=G,boot=np.array(b),eb=np.array(e))
    if not quiet: print('%-30s mirror price %.3f [%.3f-%.3f] | mirrors per figure above the count %+.3f [%+.3f, %+.3f] | n %d places %d'%(name,r['m'],r['lo'],r['hi'],r['excess'],r['elo'],r['ehi'],r['n'],G),flush=True)
    return r
if __name__=='__main__':
    from a15_check2 import close
    from a9_whim import Mb,Ml
    rng=np.random.default_rng(12);T={k:table(k) for k in range(4,17)}
    def alpha(al):
        p=np.ones(1);o={}
        for k in range(4,12): p=(al*(k-3)*(p@Mb[k])+(1-al)*k*(p@Ml[k]))/(al*(k-3)+(1-al)*k);o[k+1]=p
        return o
    print('sets of figures with the same joints that can tell',len(names))
    for al in(0,.2,.35,.5,.65,.8):
        P=alpha(al);k_=[];c_=[]
        for _ in range(9000):
            k=int(rng.integers(8,13));A=read(T[k][rng.choice(len(T[k]),p=P[k]/P[k].sum())]['code']);inner=[(u,v) for u,v in stretches(A) if len(A[u])>1 and len(A[v])>1]
            k_.append(k);c_.append(canon(close(A,[e for e in inner if rng.random()<.3])))
        test('check: no liking, body %.2f'%al,k_,c_,np.arange(len(k_)),B=100)
