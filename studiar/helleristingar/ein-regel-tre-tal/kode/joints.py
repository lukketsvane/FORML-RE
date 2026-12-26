"""How far each kind of figure lies from the count, split without remainder into two parts: which joints it has, and how the same joints are strung together.
Close joints are left open, so all figures with 6 to 12 limbs are used. Luck is measured by throwing as many figures by the count (first part) or by the count among forms with the same joints (second part)."""
import sys;sys.path.insert(0,'work')
from openw import *
from collections import defaultdict
def stock(A): return tuple(sorted((len(A[u]),sum(len(A[v])==1 for v in A[u])) for u in A if len(A[u])>1))
P1=np.exp(LL[ONE]);REV={i:km for km,i in KEY.items()};GRP=defaultdict(list)
for i,(k,m) in REV.items():
    A=read(m);GRP[k,sum(len(v)>1 for v in A.values())].append((i,stock(A)))
CLS=[]   # one entry per (limbs, joints left): rows, joint sets
for g,v in GRP.items():
    ix=np.array([i for i,_ in v]);s={};c=np.array([s.setdefault(x,len(s)) for _,x in v]);p=P1[ix];CLS.append((g,ix,c,p/p.sum(),[x for x in s]))
def g2(o,e): m=o>0;return 2*(o[m]*np.log(o[m]/e[m])).sum()
def split(j,B=150,seed=1):
    x=np.bincount(j,minlength=LL.shape[1]).astype(float);rng=np.random.default_rng(seed);A=[0.,0.];L=[np.zeros(B),np.zeros(B)];off=[0.,0.];loff=[0.,0.]
    for g,ix,c,p,_ in CLS:
        o=x[ix];n=o.sum()
        if n==0: continue
        J=np.bincount(c,weights=o);pj=np.bincount(c,weights=p);q=p/pj[c]
        A[0]+=g2(J,n*pj);A[1]+=g2(o,J[c]*q);off[0]+=abs(J-n*pj).sum()/2;off[1]+=abs(o-J[c]*q).sum()/2
        for b in range(B):
            y=rng.multinomial(int(n),pj);L[0][b]+=g2(y.astype(float),n*pj);loff[0]+=abs(y-n*pj).sum()/2/B
            z=np.zeros(len(ix))
            for s in np.flatnonzero(J):
                m=np.flatnonzero(c==s)
                if len(m)>1: z[m]=rng.multinomial(int(J[s]),q[m])
                else: z[m]=J[s]
            L[1][b]+=g2(z,J[c]*q);loff[1]+=abs(z-J[c]*q).sum()/2/B
    n=len(j);r=dict(n=n)
    for i,t in enumerate(('joints','strung')): r[t]=dict(G=A[i],luck=L[i].mean(),sd=L[i].std(),p=((L[i]>=A[i]).sum()+1)/(B+1),bits=(A[i]-L[i].mean())/2/n/np.log(2),off=100*off[i]/n,loff=100*loff[i]/n)
    return r
if __name__=='__main__':
    E,M,C,S,Z=sets();c=E.catalogue;p=E.technique=='painting';Mm=M[M.set.str.contains('mammal')];Mo=M[~M.set.str.contains('mammal|plant')];out={}
    J=dict(ships=E[c=='bronze_age_ship'],goats=E[c=='caprid'],four=E[c=='quadruped_other'],painted=E[p],people=E[c=='anthropomorph'],allrock=E,sketches=S,mammals=Mm,otheranimals=Mo,chairs=C,thrown=pd.concat(Z.values()))
    from joblib import Parallel,delayed
    R=Parallel(3)(delayed(split)(q.j.to_numpy()) for q in J.values())
    for n,r in zip(J,R):
        a,b=r['joints'],r['strung'];print(f"{n:14s} n {r['n']:6d} | joints: {a['bits']*1000:7.1f} thousandths of a question per figure, p {a['p']:.3f}, off {a['off']:.1f} (luck {a['loff']:.1f}) | strung: {b['bits']*1000:6.1f}, p {b['p']:.3f}, off {b['off']:.1f} (luck {b['loff']:.1f}) | share of joints {100*a['bits']/max(a['bits']+max(b['bits'],0),1e-9):.0f}")
        out[n]=r
    json.dump(out,open('work/joints.json','w'))
