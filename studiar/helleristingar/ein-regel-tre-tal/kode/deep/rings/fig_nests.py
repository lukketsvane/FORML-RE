"""Rings in rings, every round nest with three closed figures or more. Those that go one in another, those that stand side by side, and 57 places that the count keeps for those that do both"""
from nests import *
from matplotlib.patches import Circle
from matplotlib.path import Path
import cv2
also_atlas();T=paths();q=pd.read_pickle('deep/rings/N0.pkl');q=q[~q.id.isin(AVOID)].reset_index(drop=True)
def mild(p):
    """an outline traced in steps of a pixel is drawn without the steps"""
    from scipy.ndimage import gaussian_filter1d as g
    q=np.vstack([p,p[:1]]);e=np.abs(np.diff(q,axis=0));l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k]
    if l[e.min(1)<1e-3*l].sum()<.6*l.sum(): return p
    px=np.percentile(l,10);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    if s[-1]<70*px: return p
    u=np.arange(0,s[-1],px/4);return np.c_[[g(np.interp(u,s,q[:,i]),5.,mode='wrap') for i in (0,1)]].T
DROP='hr_2b034b47d639_002 sc3-p300-02 hr_bec636ae9b10_001 hr_ba6f44d25f22_000 sc3-p300-01 sc3-p301-01 sc3-p301-02 sc3-p448-01 hr_69d0f42114ae_000 sc3-p389-02 alp-sc13_2-p063-m07 hr_b53ade67760d_000'.split()   # writing, a number, frames of modern plates, panels of knots
def cut(t):
    """only the nest: the polygons within the box of its outermost ring, centred, longest side 1, y up"""
    P=[p for s in T[t.id][1:] for p in polys(s)];lo=np.min([p.min(0) for p in P],0);hi=np.max([p.max(0) for p in P],0);w=hi-lo;s=496/w.max();o=(512-w*s)/2;Q=[(p-lo)*s+o for p in P];K=[p for p in Q if p[:,0].min()>=t.x-3 and p[:,0].max()<=t.x+t.w+3 and p[:,1].min()>=t.y-3 and p[:,1].max()<=t.y+t.h+3 and np.ptp(p,0).max()>4];c=[t.x+t.w/2,t.y+t.h/2];B=max(K,key=lambda p:abs(area(p)));b=Path(cv2.convexHull(B.astype(np.float32))[:,0]);K=[p for p in K if p is B or b.contains_point(p.mean(0),radius=0)];return [mild(p-c)/max(t.w,t.h)*[1,-1] for p in K]
if __name__=='__main__':
    q=q[~q.id.isin(DROP)].sort_values(['n','code'],kind='stable')
    a3,b3=q[(q.n==3)&(q.kind=='line')],q[(q.n==3)&(q.kind=='side')];a4,b4,c4=[q[(q.n>3)&(q.kind==k)] for k in ('line','side','both')];ex=round(sum(orders(n)[2] for n in q.n[q.n>3]));print(len(a3),len(b3),len(a4),len(b4),len(c4),ex)
    n=14;c=141/n;R=c*.985;g=7.4;m=n//2;rows=-(-max(len(a3),len(b3))//m)+sum(-(-k//n) for k in (len(a4),len(b4),ex));H=rows*R+4*g+.4;f=page(141,H);ax=canvas(f);y=[H-.2]
    def put(z,x0,per,y0):
        for i,t in enumerate(z.itertuples()): ax.add_patch(PathPatch(compound([p*c*.88+np.array([x0+(i%per+.5)*c,y0-(i//per+.5)*R]) for p in cut(t)]),facecolor=INK,edgecolor=INK,lw=.12))
    def head(l,r=''): y[0]-=g;ax.text(0,y[0]+2.5,l,fontsize=10,va='center');ax.text(141,y[0]+2.5,r,fontsize=10,ha='right',va='center')
    head('three, one in another','three, side by side');put(a3,0,m,y[0]);put(b3,m*c,m,y[0]);ax.plot([70.5,70.5],[y[0]-rows*0-5*R+1,y[0]-1],color=MID,lw=.4);y[0]-=-(-max(len(a3),len(b3))//m)*R
    head('four or more, one in another');put(a4,0,n,y[0]);y[0]-=-(-len(a4)//n)*R
    head('four or more, side by side');put(b4,0,n,y[0]);y[0]-=-(-len(b4)//n)*R
    head('four or more, both')
    for i in range(len(c4),ex): ax.add_patch(Circle(((i%n+.5)*c,y[0]-(i//n+.5)*R),c*.42,facecolor='none',edgecolor='#a8a8a8',lw=.45))
    put(c4,0,n,y[0]);print('height',H)
    f.savefig('deep/rings/figs/nests.pdf');f.savefig('deep/rings/figs/nests.png',dpi=150)
