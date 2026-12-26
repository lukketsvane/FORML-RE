"""The measured axis of a carved figure in the coordinates of draw.outline (longest side 1, centred, y up)."""
import sys,pickle;sys.path.insert(0,'work')
import numpy as np
from functools import lru_cache
from draw import *
from draw import paths
from geom import polys,raster
from final import TAU,S,SIZE
from skel2 import Tree,body
@lru_cache(None)
def tree_of(fid):
    im=raster([c for q in paths()[fid][1:] for c in polys(q)],SIZE);t=Tree(body(im,2)[0]);t.prune(TAU*S,1.);c=np.array([SIZE/2+12,SIZE/2+12]);w=S  # body() pads the picture with 12 pixels
    q=lambda X:np.c_[(X[:,0]-c[0])/w,-(X[:,1]-c[1])/w]
    E=[(u,v,q(np.asarray(p,float)),np.asarray(p,float)[:,2]/w) for u,v,L,p in t.E.values()];tips=[q(np.asarray(t.N[u],float)[None])[0] for u in t.inc if t.inc[u] and t.deg(u)==1];jn=[q(np.asarray(t.N[u],float)[None])[0] for u in t.inc if t.inc[u] and t.deg(u)>2];return E,tips,jn
def axis(ax,fid,x,y,size,color='white',lw=.8,z=5,flip=False,dots=0,dc=None):
    E,tips,jn=tree_of(fid);g=np.array([-1 if flip else 1,1])
    for u,v,p,r in E: q=p*g*size+[x,y];ax.plot(q[:,0],q[:,1],color=color,lw=lw,zorder=z,solid_capstyle='round',solid_joinstyle='round')
    if dots:
        for p in tips: q=p*g*size+[x,y];ax.plot(*q,'o',ms=dots,color=dc or color,mew=0,zorder=z+1)
