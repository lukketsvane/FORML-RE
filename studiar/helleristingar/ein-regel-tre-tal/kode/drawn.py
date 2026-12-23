"""New drawings of known form, grown by the law itself (a lone limb weighs w, all else 1), as thick as rock figures, read by the paper's program. One process, a time limit, results appended."""
import sys,pickle,time,os;sys.path.insert(0,'work');sys.path.insert(0,'work')
import cv2;cv2.setNumThreads(1)
from crowd3 import *
from crowd import W
import pandas as pd
class LawFig(Known):
    def __init__(s,r,w): super().__init__(r,.5);s.w=w
    def weigh(s):
        deg={}
        for u,v in s.G: deg[u]=deg.get(u,0)+1;deg[v]=deg.get(v,0)+1
        tips={u for u in deg if deg[u]==1};at={}
        for u,v in s.G:
            for a,b in ((u,v),(v,u)):
                if a in tips and b not in tips: at[b]=at.get(b,0)+1
        o=[]
        for u,v in s.G:
            t,j=(u,v) if u in tips else (v,u);o.append(s.w if (t in tips and at.get(j,0)==1) else 1.)
        return np.array(o)
    def add(s,tries=200):
        r=s.r
        for _ in range(tries):
            w=s.weigh();j=int(r.choice(len(s.E),p=w/w.sum()));C=s.E[j][0];l=np.hypot(*np.diff(C,axis=0).T).sum();C=resample(C,max(10,int(l/.004)));m=len(C);i=int(r.integers(1,m-1));p=C[i];g=C[min(i+2,m-1)]-C[max(i-2,0)];th=np.arctan2(g[1],g[0]);tr=s.on[j];h=s.B/2 if tr else W/2
            if tr and abs(p[0])>.5-s.B/2: h=W/2
            if (s.E[j][1] and i/m*l<1.5*W) or (s.E[j][2] and (1-i/m)*l<1.5*W): continue
            N=stroke(p,th+r.choice([-1,1])*(np.pi/2+r.normal(0,.3)),float(np.clip(r.lognormal(np.log(.2),.42),.09,.5))+h,r.normal(0,.22));far=np.hypot(*(N-p).T)>h+1.2*W
            if not far.any(): continue
            D=np.concatenate([np.sqrt(((N[far][:,None]-e[0][None])**2).sum(-1)).min(1)-((s.B if o else W)/2) for e,o in zip(s.E,s.on)]).min()
            if D<1.1*W: continue
            e=s.E.pop(j);s.on.pop(j);s.E+=[[C[:i+1],e[1],False],[C[i:],False,e[2]],[N,False,True]];s.on+=[tr,tr,False];s.hist.append(N);u,v=s.G.pop(j);n=s.n;s.n+=2;s.G+=[(u,n),(n,v),(n,n+1)];return True
        return False
def one(w,k,seed,t2):
    for t in range(40):
        f=LawFig(np.random.default_rng([seed,t]),w);f.B=max(W,2*t2*1.12)
        if all(f.add() for _ in range(k-2)): break
    else: return None
    try:
        t=Tree(body(draw(f),2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);return w,k,f.true(),sum(t.deg(u)==1 for u in ks),reading(N,E,np.random.default_rng(seed))[0],code(N,E,1.),code(N,E,1.5),code(N,E,2.),float(N[:,3].max())/S,t2
    except Exception: return None
if __name__=='__main__':
    seed,limit=int(sys.argv[1]),float(sys.argv[2]);WS=[float(x) for x in sys.argv[3].split(',')]
    from base import usable
    D=pd.read_parquet('work/D.parquet',columns=['share','media_type','mclass','dup','k_t33','maxr']);T=D[usable(D)&~D.dup&D.k_t33.between(6,12)].maxr.to_numpy();r=np.random.default_rng([77,seed]);t0=time.time();c0=time.process_time();out=[];n=0
    while time.time()-t0<limit:
        w=WS[n%len(WS)];k=int(r.choice([5,6,7,8,9,10,11,12],p=[.10,.24,.20,.16,.12,.08,.06,.04]));x=one(w,k,int(r.integers(1e9)),float(r.choice(T)));n+=1
        if x: out.append(x)
    pickle.dump(out,open(f'work/drawn_{seed}.pkl','wb'));print('made',len(out),'of',n,'wall',round(time.time()-t0,1),'cpu',round(time.process_time()-c0,1))
