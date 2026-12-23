"""Raup's block with four numbers in two pictures. Left: shells drawn from three numbers (Raup 1966, fig. 3 and 4, redrawn from the same formulas): W, how fast the tube widens in a turn, D, how far it lies from the axis, T, how far it slides down. Drawn as the tube seen from the side, in grey steps by depth."""
import sys;sys.path.insert(0,'work')
from draw import *
from matplotlib.collections import PolyCollection
def shell(W,D,T,turns=4.6,n=110,m=48,S=1.):
    """rings of a tube with circular mouth. After one turn all lengths are W times as great. D = inner edge / outer edge of the mouth measured from the axis. T = slide down the axis per unit of drift away from it."""
    th=np.linspace(-2*np.pi*turns,0,int(n*turns));g=W**(th/(2*np.pi));rc=(1+D)/2;a=(1-D)/2*S;ph=np.linspace(0,2*np.pi,m)
    R=g[:,None]*(rc+a*np.cos(ph)[None]);Z=-g[:,None]*rc*T+g[:,None]*a*np.sin(ph)[None];return R*np.cos(th)[:,None],R*np.sin(th)[:,None],Z
def draw(ax,W,D,T,x,y,size,tilt=.0,turn=0.,turns=4.6,light=(-.45,.55,.7)):
    X,Y,Z=shell(W,D,T,turns);c,s=np.cos(turn),np.sin(turn);X,Y=X*c-Y*s,X*s+Y*c;ct,st=np.cos(tilt),np.sin(tilt)
    # look along -Y: screen (X,Z), depth Y; tilt turns the axis towards us
    U=X;V=Z*ct-Y*st;Q=Y*ct+Z*st
    P=np.stack([U,V,Q],-1);A=P[:-1,:-1];B=P[1:,:-1];C=P[1:,1:];E=P[:-1,1:];N=np.cross(C-A,E-B);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    L=np.array(light)/np.linalg.norm(light);M=(A+B+C+E)/4;N=np.where((N[...,2]>0)[...,None],N,-N);l=np.clip((N*np.array([L[0],L[1],L[2]])).sum(-1),0,1)
    lo=np.array([U.min(),V.min()]);hi=np.array([U.max(),V.max()]);k=size/max(hi-lo);F=np.stack([A,B,C,E],2)[...,:2].reshape(-1,4,2);F=(F-(lo+hi)/2)*k+[x,y];o=np.argsort(M[...,2].ravel());g=(.10+.86*l**.9).ravel()
    col=np.repeat(g[:,None],3,1);ax.add_collection(PolyCollection(F[o],facecolors=col[o],edgecolors=col[o],linewidths=.3,antialiaseds=False,zorder=3,rasterized=True))
    return (hi-lo)*k
if __name__=='__main__':
    W_,H=141,44;fig=page(W_,H);ax=canvas(fig)
    J=[(2.,.0,0.,np.pi/2,0.),(1.9,.42,0.,np.pi/2,0.),(1.35,.02,3.6,.12,.3),(1.7,.02,1.4,.2,.3),(1e4,.0,.35,.35,2.6)]
    for j,(W,D,T,t,u) in enumerate(J): draw(ax,W,D,T,14.1+28.2*j,H/2,25 if j!=2 else 30,t,u,turns=4.6 if W<100 else .55)
    fig.savefig('work/figs/shells.pdf',dpi=800);fig.savefig('work/figs/shells.png',dpi=150)
