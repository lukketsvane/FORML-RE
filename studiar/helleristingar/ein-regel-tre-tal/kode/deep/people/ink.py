"""draws a figure as soft does, but one that is only an outline is filled, as the program reads it"""
import sys;sys.path.insert(0,'work')
from deep import *
from draw import Path
import cv2
_t={}
def hollow(fid):
    """share of the filled figure that is ink"""
    if fid not in _t:
        P=outline(fid);S=400;f=lambda P,r:cv2.fillPoly(np.zeros((S,S),np.uint8),P,1) if r is None else sum(cv2.fillPoly(np.zeros((S,S),np.int32),[p],1) for p in P)
        q=[np.round((p+.52)*S*.96).astype(np.int32) for p in P];ink=cv2.fillPoly(np.zeros((S,S),np.uint8),q,1);full=(f(q,1)>0);_t[fid]=ink.sum()/max(full.sum(),1)
    return _t[fid]
def draw(ax,fid,x,y,size,color=INK,z=3,cut=.45):
    if hollow(fid)>=cut: return soft(ax,fid,x,y,size,color,z)
    V=[];C=[]
    for p in outline(fid):
        if area(p)<0: p=p[::-1]
        p=p*size+[x,y];V.append(np.r_[p,p[:1]]);C+=[Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(np.vstack(V),C),facecolor=color,edgecolor='none',zorder=z))
