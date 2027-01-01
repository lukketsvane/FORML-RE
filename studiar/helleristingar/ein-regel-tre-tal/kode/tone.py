"""A figure in grey with some of its limbs in black. Every spot of ink goes with the nearest stretch of the middle line; the chosen stretches are drawn black, cut by the outline."""
import sys;sys.path.insert(0,'work')
from deep import *
from fig_alive import *
from geom import polys
from scipy.spatial import cKDTree
GREY='#bcbcbc'
def dense(e,step=.004):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))];n=max(2,int(d[-1]/step));t=np.linspace(0,d[-1],n);return np.c_[np.interp(t,d,e[:,0]),np.interp(t,d,e[:,1])]
class Fig:
    def __init__(s,im):
        s.E,s.P,s.A=medial(im);a=np.pad(np.asarray(im)>0,12).astype(np.uint8);C=[z[:,0].astype(float) for z in cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(z)>24];X=np.vstack(C);lo,hi=X.min(0),X.max(0);s.c=(lo+hi)/2;s.w=(hi-lo).max();s.a=a
        s.tips={v:e[-1] if s.E[i][1]==v else e[0] for i,(u,w,e) in enumerate(s.E) for v in (u,w) if len(s.A[v])==1}
    def edge(s,xy):
        """the stretch that ends in the tip nearest to xy (own frame, y up, longest side 1)"""
        v=min(s.tips,key=lambda v:np.hypot(*(s.tips[v]-xy)));return next(i for i,(u,w,e) in enumerate(s.E) if v in (u,w))
    def region(s,I,grow=1):
        T=[dense(e) for _,_,e in s.E];lab=np.concatenate([np.full(len(t),i) for i,t in enumerate(T)]);y,x=np.nonzero(s.a);q=(np.c_[x,y]-s.c)/s.w*[1,-1];_,j=cKDTree(np.vstack(T)).query(q);m=np.zeros_like(s.a);m[y,x]=np.isin(lab[j],list(I));m=cv2.dilate(m,np.ones((2*grow+1,)*2,np.uint8));C,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [(z[:,0]-s.c)/s.w*[1,-1] for z in C if len(z)>8]
    def draw(s,ax,x,y,size,I=(),light=GREY,dark=INK,z=3,rot=0.,own=None):
        """own: polygons of the outline in the same frame (the exact ones), else those of the bitmap"""
        R=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]]);f=lambda p:np.asarray(p)@R.T*size+[x,y];O=compound([f(p) for p in (own or s.P)]);ax.add_patch(PathPatch(O,facecolor=light,edgecolor='none',lw=0,zorder=z))
        if len(I):
            b=PathPatch(compound([f(p) for p in s.region(I)]),facecolor=dark,edgecolor='none',lw=0,zorder=z+1);ax.add_patch(b);b.set_clip_path(O,ax.transData)
def box(P,rot=0.):
    R=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]]);X=np.vstack(P)@R.T;return X.min(0),X.max(0)
