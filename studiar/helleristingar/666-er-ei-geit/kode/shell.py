"""a shell with 95 chambers: a dot in the middle, then every drawing that eight lines can make, in order; each chamber holds a real figure, one is empty"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
import numpy as np
from shapely import affinity as af
from shapely.geometry import Polygon as SP
from shapely.prepared import prep
SIG={60442:.7,29987:.5,52181:.7,33274:.8,487:.8,1717:.8,30451:.8,21183:.6,34762:.8}                 # a little less smoothing where a small line would be lost
class Shell:
    """outer wall r = R W^(-(T-t)/2pi); cell k (1..94) from t_k to t_k+d; everything else follows"""
    def __init__(s,W=1.45,q=.9,R=1.,end=0.,turn=1,n=94):
        s.W,s.R,s.n,s.turn=W,R,n,turn;s.per=np.pi*(W+1)/(q*(W-1));s.d=2*np.pi/s.per;s.end=end
    def r(s,k): return s.R*s.W**(-(s.n-k)/s.per)                      # wall radius where cell k ends
    def ang(s,k): return s.end-s.turn*(s.n-k)*s.d
    def pt(s,k,r=None): r=s.r(k) if r is None else r;a=s.ang(k);return np.array([r*np.cos(a),r*np.sin(a)])
    def wall(s,k0,k1,m=8):
        K=np.linspace(k0,k1,max(int((k1-k0)*m),2)+1);return np.array([s.pt(k) for k in K])
    def inner(s,k0,k1,m=8):
        K=np.linspace(k0,k1,max(int((k1-k0)*m),2)+1);return np.array([s.pt(k,s.r(k)/s.W) for k in K])
    def septum(s,k,bow=.0,m=12):
        """the wall between cell k and k+1, bowed towards the older cell like in a nautilus"""
        u=np.linspace(0,1,m+1);r=s.r(k)*(1/s.W+(1-1/s.W)*u);a=s.ang(k)-s.turn*s.d*bow*4*u*(1-u);return np.c_[r*np.cos(a),r*np.sin(a)]
    def cell(s,k,bow=0.): return SP(np.vstack([s.inner(k-1,k),s.septum(k,bow),s.wall(k-1,k)[::-1],s.septum(k-1,bow)[::-1]])).buffer(0)
def fit(G,cell,marg,hi,lab=None):
    """largest size and best place for the figure G inside the chamber"""
    H=G.convex_hull;b=H.bounds;H=af.translate(H,-(b[0]+b[2])/2,-(b[1]+b[3])/2);c=cell.buffer(-marg)
    if lab is not None: c=c.difference(lab)
    P_=prep(c);x0,y0,x1,y1=c.bounds;m=c.representative_point();C0=cell.centroid;best=(0,C0.x,C0.y);w=x1-x0
    O=[(C0.x+a*w,C0.y+e*w) for a in np.linspace(-.26,.26,11) for e in np.linspace(-.26,.26,11)];O.sort(key=lambda o:(o[0]-C0.x)**2+(o[1]-C0.y)**2)
    lo,up=0.,hi
    for _ in range(9):
        mid=(lo+up)/2;K=af.scale(H,mid,mid,origin=(0,0));hit=next((o for o in O if P_.contains(af.translate(K,*o))),None)
        if hit: lo=mid;best=(mid,*hit)
        else: up=mid
    return best,((b[0]+b[2])/2,(b[1]+b[3])/2)
