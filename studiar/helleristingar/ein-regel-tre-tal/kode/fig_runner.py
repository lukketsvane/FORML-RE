"""The runner on the Brandberg: a full page with the six limbs numbered, and the same runner before the sixth limb, with the seven places where it can go."""
import sys;sys.path.insert(0,'work')
import cv2
from draw import *
from axis import tree_of
from base import pd
RID=61705;N=2400;pad=60;s=N-2*pad;fid=pd.read_parquet('work/D.parquet',columns=['id','i']).set_index('i').id[RID];E,tips,_=tree_of(fid);P=outline(fid);px=lambda q:np.c_[(q[:,0]+.5)*s+pad,(.5-q[:,1])*s+pad]
im=np.zeros((N,N),np.uint8);cv2.fillPoly(im,[np.round(px(p)*16).astype(np.int32) for p in P],1,shift=4)
smooth=lambda m,g=9:(cv2.GaussianBlur(m.astype(np.float32),(0,0),g)>.5).astype(np.uint8)
vec=lambda m:[np.c_[(c[::4,0,0]-pad)/s-.5,.5-(c[::4,0,1]-pad)/s] for c in cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(c)>120]
near=lambda a,b:np.allclose(a,b,atol=1e-6);tip=lambda p:[z for z in (0,-1) if any(near(p[z],t) for t in tips)];length=lambda p:np.hypot(*np.diff(p,axis=0).T).sum()
full=smooth(im);limbs=[(p if tip(p)[0]==-1 else p[::-1],r) for _,_,p,r in E if tip(p)];k=min(range(len(limbs)),key=lambda j:np.hypot(*(limbs[j][0][-1]-[-.28,-.02])));goner=limbs[k][0];base=goner[0]
# take that limb away: every point of the figure belongs to the nearest line, and what belongs to the limb goes, but for the root
own=np.full((N,N),-1);d=np.full((N,N),1e9,np.float32)
for j,(_,_,p,_) in enumerate(E):
    c=np.ones((N,N),np.uint8);cv2.polylines(c,[np.round(px(p)*16).astype(np.int32)],False,0,1,cv2.LINE_8,4);q=cv2.distanceTransform(c,cv2.DIST_L2,5);m=q<d;d[m]=q[m];own[m]=j
gone=next(j for j,(_,_,p,_) in enumerate(E) if tip(p) and near(p[tip(p)[0]],goner[-1]));rb=min(r[0] if near(p[0],base) else r[-1] for _,_,p,r in E if near(p[0],base) or near(p[-1],base));yy,xx=np.mgrid[0:N,0:N];b=px(base[None])[0]
less=full.copy();less[(own==gone)&(np.hypot(xx-b[0],yy-b[1])>rb*s*.98)]=0;_,l,st,_=cv2.connectedComponentsWithStats(less);less=smooth((l==st[1:,4].argmax()+1).astype(np.uint8),13)
# the seven stretches that are left: the two at the base are one
two=[p if near(p[-1],base) else p[::-1] for j,(_,_,p,_) in enumerate(E) if j!=gone and (near(p[0],base) or near(p[-1],base))];S=[p for j,(_,_,p,_) in enumerate(E) if j!=gone and not (near(p[0],base) or near(p[-1],base))]+[np.r_[two[0],two[1][::-1][1:]]]
def mid(p,f=.5): c=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];return np.array([np.interp(f*c[-1],c,p[:,0]),np.interp(f*c[-1],c,p[:,1])])
def runner(name,m,W=165,H=239,size=152.,c=(82.5,122.)):
    fig=page(W,H);ax=canvas(fig);Q=[q*size+np.array(c) for q in vec(m)];ax.add_patch(PathPatch(compound(Q),facecolor=INK,edgecolor='none'));return fig,ax,lambda p:np.asarray(p)*size+np.array(c)
if __name__=='__main__':
    print(len(E),'stretches,',len(limbs),'limbs; without one',len(S),'stretches')
    fig,ax,f=runner('runner',full)
    # numbers beside the tips, from the head on clockwise
    T=sorted(range(6),key=lambda j:-np.arctan2(*(limbs[j][0][-1]-[-.02,.05])[::-1]));T=T[next(i for i,j in enumerate(T) if limbs[j][0][-1][1]==max(l[0][-1][1] for l in limbs)):]+T[:next(i for i,j in enumerate(T) if limbs[j][0][-1][1]==max(l[0][-1][1] for l in limbs))]
    for n,j in enumerate(T):
        p,r=limbs[j];v=p[-1]-p[max(0,len(p)-14)];v=v/np.hypot(*v);e=f(p[-1]+v*(r[-1]+.022)) if n else f(max(np.vstack(vec(full)),key=lambda z:z[1]))+[0,4.2];ax.text(*e,str(n+1),fontsize=13,ha='center',va='center')
    fig.savefig('work/figs/runner.pdf');fig.savefig('work/figs/runner.png',dpi=60)
    fig,ax,f=runner('runner',full);from matplotlib.patches import Circle;x,y=f(mid(goner,.42));ax.add_patch(Circle((x,y),3.1,facecolor='white',edgecolor='none',zorder=5));ax.text(x,y-.15,str(1+next(n for n,p in enumerate(sorted(S,key=lambda p:(-mid(p)[1]))) if min(np.hypot(*(p-base).T))<1e-6)),fontsize=12.5,ha='center',va='center_baseline',zorder=6);fig.savefig('work/figs/runner_end.pdf');fig.savefig('work/figs/runner_end.png',dpi=60)
    fig,ax,f=runner('runner7',less);from matplotlib.patches import Circle
    A=sorted(S,key=lambda p:(-mid(p)[1]))
    for n,p in enumerate(A): x,y=f(mid(p));ax.add_patch(Circle((x,y),3.1,facecolor='white',edgecolor='none',zorder=5));ax.text(x,y-.15,str(n+1),fontsize=12.5,ha='center',va='center_baseline',zorder=6);print(n+1,'limb' if tip(p) else 'body',mid(p).round(2))
    fig.savefig('work/figs/runner7.pdf');fig.savefig('work/figs/runner7.png',dpi=75)
