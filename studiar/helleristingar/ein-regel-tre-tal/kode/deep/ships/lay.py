import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from deep import *
from scipy.ndimage import gaussian_filter1d as g1
T=pd.read_pickle('deep/ships/turn0.pkl')
def smooth(O):
    """an outline traced in steps of a pixel, without the steps"""
    e=np.vstack([np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O]);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=e.min(1)<1e-3*l
    if l[flat].sum()/l.sum()<.6: return O
    px=np.percentile(l[flat],10);P=[]
    for p in O:
        q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if s[-1]<9*px: continue
        t=np.arange(0,s[-1],px/4);P.append(np.c_[[g1(np.interp(t,s,q[:,i]),4.,mode='wrap') for i in (0,1)]].T)
    return P or O
def level(f):
    """the ship turned until its hull lies level and its strokes stand up; length 1, left foot at 0, y from 0"""
    a,b=T[f]['nv'];P=[np.c_[p[:,0]*b-p[:,1]*a,p[:,0]*a+p[:,1]*b] for p in smooth(outline(f))];v=np.vstack(P);lo,hi=v.min(0),v.max(0);w=hi[0]-lo[0];return [(p-lo)/w for p in P],(hi[1]-lo[1])/w,w
def put(ax,P,x,y,s,color=INK,z=3):
    """points closer to the line than a hundredth of a millimetre are left out"""
    import cv2;Q=[cv2.approxPolyDP(np.round(p*s*2000).astype(np.int32)[:,None],24,True)[:,0]/2000+[x,y] for p in P];Q=[q for q in Q if len(q)>2];ax.add_patch(PathPatch(compound(Q),facecolor=color,edgecolor='none',lw=0,zorder=z))
