"""Are the strokes real strokes, or outlines with a gap, whose own line the program took for the body? An open outline gives itself away: its longest line runs round and almost comes back to where it began, and encloses an area. The six steps from stroke to body, without every figure that does so."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured,Q
import cv2,pickle
from geom import polys,raster
from skel2 import Tree,body
from final import TAU,S as SIDE
def far(t,a):
    D={a:(0.,None,None)};st=[a]
    while st:
        u=st.pop()
        for i in t.inc[u]:
            x,y,L,P=t.E[i];v=y if x==u else x
            if v not in D: D[v]=(D[u][0]+L,u,i);st.append(v)
    return max(D,key=lambda k:D[k][0]),D
def line(P):
    """of the longest line through the figure: from end to end against its length, and how round the area it encloses is"""
    cv2.setNumThreads(1);f,m,*_=body(raster([c for s in P[1:] for c in polys(s)],512),2);t=Tree(f);t.prune(TAU*SIDE,1.);a,_=far(t,next(u for u in t.inc if t.inc[u]));u,D=far(t,a);L=D[u][0];o=[]
    while D[u][1] is not None: p,e=D[u][1],D[u][2];q=t.E[e][3][:,:2];o.append(q if t.E[e][0]==u else q[::-1]);u=p
    W_=np.vstack(o);d=float(np.hypot(*(W_[0]-W_[-1])));A=abs(float(W_[:,0]@np.roll(W_[:,1],-1)-W_[:,1]@np.roll(W_[:,0],-1)))/2;return d/L,4*np.pi*A/(L+d)**2
E=measured(Q);E['by']=E.source.astype(str)+'|'+E.site.astype(str);X=pickle.load(open('work/paths.pkl','rb'));R=np.array(Parallel(4,batch_size=50)(delayed(line)(X[i]) for i in E.id));out=(R[:,0]<.45)&(R[:,1]>.35)
print(len(E),'clear figures,',out.sum(),'run round like an open outline')
for a,b in zip([0,1.3,2,3,4.5,6],[1.3,2,3,4.5,6,1e9]):
    z=(E.B>a)&(E.B<=b);q=E[z&~out].reset_index(drop=True);_,d=draws(q,'by',B=300);print(f"body {a} to {b}: {z.sum()} figures, {(z&out).sum()} of them out; held in the rest {100*fits(vec(q))['held']:.0f} ({lim(d.held)})")
