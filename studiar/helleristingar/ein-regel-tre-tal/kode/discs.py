"""What does the reading make of a round body? Discs with rays set at random round the rim, thinned and read like the rock figures."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from crowd import *
def disc(r,k,rad,N=512,pad=8):
    """k rays of length 1 on a disc of radius rad; angles random, no two closer than a ray and a half"""
    w=.16
    for _ in range(4000):
        a=np.sort(r.uniform(0,2*np.pi,k));g=np.diff(np.r_[a,a[0]+2*np.pi])
        if (g*rad).min()>1.7*w: break
    else: return None
    L=np.clip(r.lognormal(0,.3,k),.5,2.);R=rad+L.max()+w;sc=(N-2*pad)/(2*R);im=np.zeros((N,N),np.uint8);c=N/2;cv2.circle(im,(int(c),int(c)),int(rad*sc),1,-1)
    for t,l in zip(a,L): cv2.line(im,(int(c),int(c)),(int(c+(rad+l)*sc*np.cos(t)),int(c+(rad+l)*sc*np.sin(t))),1,max(3,int(w*sc)))
    n=cv2.GaussianBlur(r.normal(size=(N,N)).astype(np.float32),(0,0),4);n/=n.std();d=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5);return (d+n*1.3>0).astype(np.uint8)
def one(k,rad,seed):
    im=disc(np.random.default_rng(seed),k,rad)
    if im is None: return None
    try:
        t=Tree(body(im,2)[0]);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],float);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],float);return k,rad,sum(t.deg(u)==1 for u in ks),reading(N,E,np.random.default_rng(seed))[0],code(N,E,1.),code(N,E,1.5)
    except Exception: return None
if __name__=='__main__':
    r=np.random.default_rng(8);J=[(int(k),rad,int(r.integers(1e9))) for rad in (.6,1.,1.6) for k in r.choice([6,7,8,9,10,11,12],1500)];X=[x for x in Parallel(4,batch_size=20)(delayed(one)(*j) for j in J) if x];o={}
    for rad in (.6,1.,1.6):
        G=[x for x in X if x[1]==rad and 6<=x[2]<=12]
        for nm,s in (('read',G),('clear',[x for x in G if x[4]==x[3]]),('strict',[x for x in G if x[5]==x[3]])):
            if len(s)<30: print(rad,nm,len(s));continue
            O=tally([x[3] for x in s],[x[2] for x in s],6,12,True);o[f'{rad} {nm}']=dict(n=len(s),alpha=float(fit_alpha(O)));print(f'disc radius {rad} of a ray, {nm:6s} n {len(s)} alpha {fit_alpha(O):.2f} limbs as drawn {np.mean([x[0]==x[2] for x in s]):.2f}',flush=True)
    json.dump(o,open('work/discs.json','w'))
