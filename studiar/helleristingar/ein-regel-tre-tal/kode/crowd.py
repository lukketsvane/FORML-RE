"""Does the cut 'no joint in doubt' push alpha by itself? Figures grown by the rule with a thick body and limbs that may land close to other joints, read by the same program."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from synth import Fig,resample,stroke,W
from skel2 import Tree,body
from final import TAU,S
from cubic import reading
from core import code,forms,tally,law,explained
from alpha import fit_alpha
from joblib import Parallel,delayed
class Crowd(Fig):
    def __init__(s,r,al): super().__init__(r,al,0.);s.B=W*(1. if r.random()<.3 else r.uniform(1.5,5.));s.on=[True];s.body=[0]
    def add(s,tries=200):
        r=s.r
        for _ in range(tries):
            w=np.array([(1-s.al) if (e[1] or e[2]) else s.al for e in s.E]);w=w if w.sum()>0 else np.ones(len(s.E));j=r.choice(len(s.E),p=w/w.sum());C=s.E[j][0];l=np.hypot(*np.diff(C,axis=0).T).sum();C=resample(C,max(10,int(l/.004)));m=len(C);i=int(r.integers(1,m-1));p=C[i];g=C[min(i+2,m-1)]-C[max(i-2,0)];th=np.arctan2(g[1],g[0]);tr=s.on[j];h=s.B/2 if tr else W/2
            if tr and abs(p[0])>.5-s.B/2: h=W/2
            tipside=(s.E[j][1] and i/m*l<1.5*W) or (s.E[j][2] and (1-i/m)*l<1.5*W)
            if tipside: continue
            N=stroke(p,th+r.choice([-1,1])*(np.pi/2+r.normal(0,.3)),float(np.clip(r.lognormal(np.log(.2),.42),.09,.5))+h,r.normal(0,.22));far=np.hypot(*(N-p).T)>h+1.2*W
            if not far.any(): continue
            D=np.concatenate([np.sqrt(((N[far][:,None]-e[0][None])**2).sum(-1)).min(1)-((s.B if o else W)/2) for e,o in zip(s.E,s.on)]).min()
            if D<1.1*W: continue
            e=s.E.pop(j);s.on.pop(j);s.E+=[[C[:i+1],e[1],False],[C[i:],False,e[2]],[N,False,True]];s.on+=[tr,tr,False];s.hist.append(N);return True
        return False
def draw(f,N=512,pad=8):
    X=np.vstack(f.hist);R=max(f.B,W)/2+W;lo=X.min(0)-R;sc=(N-2*pad)/((X.max(0)+R-lo).max());im=np.zeros((N,N),np.uint8)
    line=lambda C,b:cv2.polylines(im,[np.round(((C-lo)*sc+pad)*16).astype(np.int32)],False,1,max(3,int(round(b*sc))),cv2.LINE_8,4)
    for C in f.hist: line(C,W)
    t=f.hist[0];line(t[(t[:,0]>-.5+f.B/2)&(t[:,0]<.5-f.B/2)],f.B);n=cv2.GaussianBlur(f.r.normal(size=(N,N)).astype(np.float32),(0,0),4);n/=n.std();d=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5);return (d+n*1.3>0).astype(np.uint8)
def one(al,k,seed):
    for t in range(40):
        f=Crowd(np.random.default_rng([seed,t]),al)
        if all(f.add() for _ in range(k-2)): break
    else: return None
    try:
        t=Tree(body(draw(f),2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);return al,k,sum(t.deg(u)==1 for u in ks),reading(N,E,np.random.default_rng(seed))[0],code(N,E,1.),code(N,E,1.5)
    except Exception: return None
if __name__=='__main__':
    n,pr=int(sys.argv[1]),int(sys.argv[2]);r=np.random.default_rng(3);J=[(al,int(k),int(r.integers(1e9))) for al in (.2,.5,.8) for k in r.choice([6,7,8,9,10,11],n,p=[.31,.23,.18,.12,.09,.07])];R=[x for x in Parallel(pr,batch_size=20)(delayed(one)(*j) for j in J) if x];L={k:law(k,cubic=True) for k in range(6,13)};o={}
    for al in (.2,.5,.8):
        G=[x for x in R if x[0]==al and 6<=x[2]<=12]
        for nm,s in (('all',G),('c1.0',[x for x in G if x[4]==x[3]]),('c1.5',[x for x in G if x[5]==x[3]])):
            O=tally([x[3] for x in s],[x[2] for x in s],6,12,True);o[f'{al} | {nm}']=dict(n=len(s),alpha=fit_alpha(O),law=explained(O,L));print(f'grown with alpha {al} {nm:5s} n {len(s):4d} ({len(s)/len(G):.2f}) alpha read {fit_alpha(O):.3f} law {explained(O,L):.3f} | limbs asked {np.mean([x[1] for x in s]):.2f} read {np.mean([x[2] for x in s]):.2f}')
    json.dump(o,open('work/crowd.json','w'),indent=1)
