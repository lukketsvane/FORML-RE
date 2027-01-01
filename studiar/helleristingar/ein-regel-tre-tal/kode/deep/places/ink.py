"""soft(), but light: the same smoothed outline with points dropped that nobody can see (a hundredth of a millimetre)"""
import sys;sys.path.insert(0,'work')
import numpy as np
from draw import outline,compound,PathPatch,INK
from scipy.ndimage import gaussian_filter1d as g
from shapely.geometry import LineString
def smooth(fid):
    P=[];O=outline(fid);L=[np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O];e=np.vstack(L);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=(e.min(1)<1e-3*l)
    if l[flat].sum()/l.sum()<.6: return O
    px=np.percentile(l[flat],10)
    for p in O:
        q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if s[-1]<9*px: continue
        t=np.arange(0,s[-1],px/2);P.append(np.c_[[g(np.interp(t,s,q[:,i]),2.5,mode='wrap') for i in (0,1)]].T)
    return P or O
def ink(ax,fid,x,y,size,color=INK,z=3,flip=False,tol=.012):
    o=[]
    for p in smooth(fid):
        p=p*size
        if len(p)>8: p=np.array(LineString(np.vstack([p,p[:1]])).simplify(tol).coords)[:-1]
        if len(p)<3: continue
        if flip: p=p*[-1,1]
        o.append(p+[x,y])
    if o: ax.add_patch(PathPatch(compound(o),facecolor=color,edgecolor='none',lw=0,zorder=z))
