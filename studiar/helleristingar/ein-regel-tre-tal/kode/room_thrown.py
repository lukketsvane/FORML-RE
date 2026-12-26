"""Controls: lines thrown with the same chance for each stretch, and with the same chance for each inch, drawn as thick as the figures and read; clear ones only."""
import sys;sys.dont_write_bytecode=True
sys.path[:0]=['work','work']
from room_len import *
import crowd
from crowd import Crowd,draw,W,resample,stroke
from skel2 import Tree,body
from core import code
from cubic import reading
from final import S
rule,a,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
class Inch(Crowd):
    """the same thrower, but the stretch is picked by its length"""
    def add(s,tries=200):
        r=s.r
        for _ in range(tries):
            w=np.array([np.hypot(*np.diff(e[0],axis=0).T).sum() for e in s.E]);j=r.choice(len(s.E),p=w/w.sum());C=s.E[j][0];l=np.hypot(*np.diff(C,axis=0).T).sum();C=resample(C,max(10,int(l/.004)));m=len(C);i=int(r.integers(1,m-1));p=C[i];g=C[min(i+2,m-1)]-C[max(i-2,0)];th=np.arctan2(g[1],g[0]);tr=s.on[j];h=s.B/2 if tr else W/2
            if tr and abs(p[0])>.5-s.B/2: h=W/2
            if (s.E[j][1] and i/m*l<1.5*W) or (s.E[j][2] and (1-i/m)*l<1.5*W): continue
            N=stroke(p,th+r.choice([-1,1])*(np.pi/2+r.normal(0,.3)),float(np.clip(r.lognormal(np.log(.2),.42),.09,.5))+h,r.normal(0,.22));far=np.hypot(*(N-p).T)>h+1.2*W
            if not far.any(): continue
            D=np.concatenate([np.sqrt(((N[far][:,None]-e[0][None])**2).sum(-1)).min(1)-((s.B if o else W)/2) for e,o in zip(s.E,s.on)]).min()
            if D<1.1*W: continue
            e=s.E.pop(j);s.on.pop(j);s.E+=[[C[:i+1],e[1],False],[C[i:],False,e[2]],[N,False,True]];s.on+=[tr,tr,False];s.hist.append(N);return True
        return False
r=np.random.default_rng(77+a);X=[];c=0
for q in range(n):
    k=int(r.choice([6,7,8,9,10,11],p=[.31,.23,.18,.12,.09,.07]));sd=int(r.integers(1e9))
    for t in range(40):
        f=(Inch if rule=='inch' else Crowd)(np.random.default_rng([sd,t]),.5)
        if all(f.add() for _ in range(k-2)): break
    else: continue
    try:
        t=Tree(body(draw(f),2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);kk=sum(t.deg(u)==1 for u in ks)
        if not 6<=kk<=12 or code(N,E,1.)!=reading(N,E,np.random.default_rng(sd))[0]: continue
        x=tests(N,E)
        if x: X.append(x)
    except Exception as e: c+=1
pickle.dump(X,open(f'work/thrown_{rule}_{a}.pkl','wb'));print(rule,a,'thrown',n,'clear',len(X),'failed',c)
