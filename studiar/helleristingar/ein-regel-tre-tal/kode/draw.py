"""Drawing helpers: a schematic for every form, exact vector silhouettes of carved figures, page style."""
import sys,pickle,os;sys.path.insert(0,'work')
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from trees import parse
from geom import polys
FD='/home/user/FORML-RE/tekstar/who-pays-for-form/kjelde/fonts_full/'
for f in os.listdir(FD): fm.fontManager.addfont(FD+f)
INK='#111111';MID='#8a8a8a';PALE='#c9c9c9';HAIR='#d9d9d9'
plt.rcParams.update({'font.family':'Crimson Pro','font.size':9,'mathtext.fontset':'custom','mathtext.rm':'Crimson Pro','mathtext.it':'Crimson Pro:italic','axes.linewidth':.5,'axes.edgecolor':INK,'xtick.major.width':.5,'ytick.major.width':.5,'xtick.major.size':2.5,'ytick.major.size':2.5,'xtick.labelsize':8,'ytick.labelsize':8,'axes.labelsize':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'savefig.facecolor':'white'})
MM=1/25.4
def radial(code):
    """equal-angle drawing of an unrooted tree; returns list of segments"""
    A=parse(code)
    if len(A)==2: return [np.array([[-1,0],[1,0]],float)]
    lv={}
    def leaves(u,p):
        c=[v for v in A[u] if v!=p];n=sum(leaves(v,u) for v in c) if c else 1;lv[(u,p)]=n;return n
    # start from the joint that splits the tips most evenly
    J=[u for u in A if len(A[u])>1];k=sum(len(v)==1 for v in A.values());best=min(J,key=lambda u:(max(leaves(v,u) for v in A[u]),u));[leaves(v,best) for v in A[best]]
    P={best:np.zeros(2)};S=[]
    def go(u,p,a0,a1):
        ch=[v for v in A[u] if v!=p];ch=sorted(ch,key=lambda v:-lv[(v,u)])
        if len(ch)>2: ch=ch[::2]+ch[1::2][::-1]
        tot=sum(lv[(v,u)] for v in ch);a=a0
        for v in ch:
            w=(a1-a0)*lv[(v,u)]/tot;m=a+w/2;P[v]=P[u]+np.array([np.cos(m),np.sin(m)]);S.append(np.array([P[u],P[v]]));go(v,u,a,a+w);a+=w
    go(best,None,np.pi/2,np.pi/2+2*np.pi);return S
def spine(code):
    """drawing along the longest path, limbs to alternating sides"""
    A=parse(code)
    if len(A)==2: return [np.array([[0,0],[2.,0]])]
    def far(a):
        D={a:0};pr={a:None};st=[a]
        while st:
            u=st.pop()
            for v in A[u]:
                if v not in D: D[v]=D[u]+1;pr[v]=u;st.append(v)
        return D,pr
    T=[u for u in A if len(A[u])==1];a=T[0];D,_=far(a);a=max(T,key=lambda u:(D[u],-u));D,pr=far(a);b=max(T,key=lambda u:(D[u],-u));P=[b]
    while pr[P[-1]] is not None: P.append(pr[P[-1]])
    S=[];pos={u:np.array([i,0.]) for i,u in enumerate(P)};S.append(np.array([pos[P[0]],pos[P[-1]]]));sd=1;on=set(P)
    def grow(v,u,p,a,l,s):
        q=p+l*np.array([np.cos(a),np.sin(a)]);S.append(np.array([p,q]));ch=[w for w in A[v] if w!=u];n=len(ch)
        for j,w in enumerate(ch): grow(w,v,q,a+(j/(n-1)-.5)*s if n>1 else a,l*.82,s*.8)
    for u in P[1:-1]:
        for v in A[u]:
            if v in on: continue
            grow(v,u,pos[u],sd*np.pi/2,.95,1.35);sd=-sd
    return S
def icon(ax,code,x,y,size,lw=1.,color=INK,kind=radial,rot=0.,z=3):
    S=kind(code);X=np.vstack(S);c=(X.min(0)+X.max(0))/2;w=np.ptp(X,0).max();R=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]])
    for s in S:
        q=(s-c)@R.T/w*size+np.array([x,y]);ax.plot(q[:,0],q[:,1],color=color,lw=lw,solid_capstyle='round',zorder=z)
_P=None
def paths():
    global _P
    if _P is None: _P=pickle.load(open('work/paths.pkl','rb'))
    return _P
def outline(fid):
    """polygons of a figure, y up, longest side 1, centred"""
    P=[p for s in paths()[fid][1:] for p in polys(s)];lo=np.min([p.min(0) for p in P],0);hi=np.max([p.max(0) for p in P],0);s=(hi-lo).max();c=(lo+hi)/2;return [np.c_[(p[:,0]-c[0])/s,-(p[:,1]-c[1])/s] for p in P]
def area(p): x,y=p[:,0],p[:,1];return .5*float((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())
def compound(P):
    """one path whose non-zero winding equals the even-odd fill of the source"""
    pt=[Path(p) for p in P];V=[];C=[]
    for i,p in enumerate(P):
        q=p[0]*.999+p[len(p)//2]*.001;d=sum(pt[j].contains_point(q) for j in range(len(P)) if j!=i);a=area(p)
        if (a>0)==(d%2==1): p=p[::-1]
        V.append(np.r_[p,p[:1]]);C+=[Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY]
    return Path(np.vstack(V),C)
def figure(ax,fid,x,y,size,color=INK,rot=0.,z=3,flip=False,lw=0):
    P=outline(fid)
    if flip: P=[p*[-1,1] for p in P]
    if rot: R=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]]);P=[p@R.T for p in P]
    q=compound([p*size+np.array([x,y]) for p in P]);ax.add_patch(PathPatch(q,facecolor=color,edgecolor='none' if lw==0 else color,lw=lw,zorder=z))
def soft(ax,fid,x,y,size,color=INK,z=3):
    """as figure, but an outline that was traced in steps of a pixel is drawn without the steps"""
    from scipy.ndimage import gaussian_filter1d as g
    P=[];O=outline(fid);L=[np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O];e=np.vstack(L);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=(e.min(1)<1e-3*l)
    if l[flat].sum()/l.sum()<.6: return figure(ax,fid,x,y,size,color,z=z)
    px=np.percentile(l[flat],10)
    for p in O:
        q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if s[-1]<9*px: continue
        t=np.arange(0,s[-1],px/4);P.append(np.c_[[g(np.interp(t,s,q[:,i]),5.,mode='wrap') for i in (0,1)]].T)
    ax.add_patch(PathPatch(compound([p*size+np.array([x,y]) for p in P]),facecolor=color,edgecolor='none',lw=0,zorder=z))
def page(w,h): return plt.figure(figsize=(w*MM,h*MM))
def canvas(fig,rect=(0,0,1,1),w=None,h=None):
    """axes in millimetres"""
    ax=fig.add_axes(rect);W,H=fig.get_size_inches()/MM;ax.set_xlim(0,rect[2]*W);ax.set_ylim(0,rect[3]*H);ax.set_axis_off();return ax
