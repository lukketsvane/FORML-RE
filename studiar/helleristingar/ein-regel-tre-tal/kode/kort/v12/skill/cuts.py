"""Where the runner is cut at its joints. The largest circle that a joint can hold touches the outline between each two of the three stretches that meet there; the cut goes from the joint to those three points."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from seven import *
near2=lambda a,b:np.hypot(*(np.asarray(a)-b))<1e-6
JN=[A7[0][-1],A7[1][-1],A7[4][0]]                                        # neck, the short arm's joint, hip
MEET=[[j for j,p in enumerate(A7) if near2(p[0],q) or near2(p[-1],q)] for q in JN]
SKIN=np.vstack([q for q in vec(less)])
def away(j,q,r=.05):
    """the way stretch j leaves the joint q"""
    p=A7[j] if near2(A7[j][0],q) else A7[j][::-1];c=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];e=np.array([np.interp(min(r,c[-1]*.6),c,p[:,0]),np.interp(min(r,c[-1]*.6),c,p[:,1])])-q;return np.arctan2(e[1],e[0])
def spokes(i):
    q=JN[i];a=sorted(((away(j,q),j) for j in MEET[i]));v=SKIN-q;d=np.hypot(*v.T);t=np.arctan2(v[:,1],v[:,0]);o=[]
    for (a0,j0),(a1,j1) in zip(a,a[1:]+a[:1]):
        w=(a1-a0)%(2*np.pi);u=(t-a0)%(2*np.pi);m=(u>.12*w)&(u<.88*w);k=np.nonzero(m)[0][d[m].argmin()];o.append((SKIN[k],j0+1,j1+1,float(d[k])))
    return o
if __name__=='__main__':
    for i,n in enumerate(('neck','short arm','hip')): print(n,JN[i].round(3),'meet',[j+1 for j in MEET[i]],[(p.round(3).tolist(),a,b,round(d,3)) for p,a,b,d in spokes(i)])
