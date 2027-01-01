"""Figure 3. The key: the runner with one limb gone, sawn through at its three joints into the seven stretches, numbered. Then the seven that come of setting a limb on each stretch in turn: six rows (grey), once three forks (black). A thin ring stands round every joint that two limbs come from. In place 5 the limb is where the painter had it.
usage: seven_new.py [out.pdf] [outline]   outline: the new limb in outline instead of filled"""
import sys;sys.path[:0]=['v12/skill','work','v11']
import warnings;warnings.filterwarnings('ignore')
ARG=sys.argv[1:];sys.argv=sys.argv[:1]
from cuts import *
from seven_draw import best,PICK
from matplotlib.patches import Circle
from geom import raster
from final import TAU,S as SC,SIZE
from skel2 import Tree,body
GREY='#9a9a9a'
# ---- the form: which joints are forks
ENDS=[]                                                                 # each stretch as (joint or tip, joint or tip)
for j,p in enumerate(A7): ENDS.append(tuple(next((f'J{i}' for i,q in enumerate(JN) if near2(e,q)),f'tip{j+1}') for e in (p[0],p[-1])))
def forks(j,q):
    """the joints with two limbs when a new limb stands at q on stretch j"""
    E=[e for i,e in enumerate(ENDS) if i!=j]+[(ENDS[j][0],'new joint'),('new joint',ENDS[j][1]),('new joint','new tip')];A={}
    for u,v in E: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    at={**{f'J{i}':x for i,x in enumerate(JN)},'new joint':q};T=[u for u in A if len(A[u])==1];assert len(T)==6 and all(len(A[u]) in (1,3) for u in A)
    return {u:(at[u],sorted(v for v in A[u] if v in T)) for u in A if len(A[u])==3 and sum(v in T for v in A[u])==2}
def reread(m):
    """the finished picture, read by the program of the paper: number of limbs, and where its forks are"""
    P=vec(m);X=np.vstack(P);lo,hi=X.min(0),X.max(0);c=(lo+hi)/2;w=(hi-lo).max();t=Tree(body(raster([p*[1,-1] for p in P],SIZE),2)[0]);t.prune(TAU*SC,1.);A={}
    for u,v,L,p in t.E.values(): A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    at=lambda u:(np.asarray(t.N[u][:2],float)-(SIZE/2+12))/SC*w*[1,-1]+c
    return sum(len(v)==1 for v in A.values()),[at(u) for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2],max(map(len,A.values()))
def sawn(gap):
    """the runner cut through at its three joints: a mask for each of the seven pieces"""
    m=less.copy();w=max(1,int(round(gap*s)))
    for i,q in enumerate(JN):
        for p,a,b,d in spokes(i): e=q+(p-q)*(1+.0125/d);cv2.line(m,tuple(int(v) for v in px(q[None])[0]),tuple(int(v) for v in px(e[None])[0]),0,w)
    _,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4);O=[]
    for p in A7: c=px(mid(p,.6 if tip(p) else .5)[None])[0].astype(int);O.append((l==np.bincount(l[c[1]-40:c[1]+40,c[0]-40:c[0]+40].ravel())[1:].argmax()+1).astype(np.uint8))
    assert len(st)-1==7 and sum(int(o.sum()) for o in O)==int(m.sum());return O
vec2=lambda m,e=.55:[np.c_[(c[:,0,0]-pad)/s-.5,.5-(c[:,0,1]-pad)/s] for c in (cv2.approxPolyDP(c,e,True) for c in cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(c)>120)]
HOW={**PICK,0:(.68,1,.2,1.1),2:(.65,-1,.1,1.1)}                           # set so that the program reads six limbs in every one
def all7():
    o=[]
    for j in range(7):
        if j==4: m,line=full,np.vstack([base[None],goner[1:]])
        else: m,line=make(j,*HOW.get(j,best(j)))
        F=forks(j,line[0]);k,R,deg=reread(m);d=[min(np.hypot(*(np.asarray(r)-a)) for r in R) for a,_ in F.values()]
        print(j+1,'limb' if tip(A7[j]) else 'body','| forks by the form',{u:v[1] for u,v in F.items()},'| read again:',k,'limbs,',len(R),'forks, at most',deg,'lines in a point, off by',[round(float(x),3) for x in d]);assert k==6 and len(R)==len(F)==(3 if j==1 else 2) and max(d)<.045
        o.append((m,line,F))
    return o
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
RING=2.5;AT=[.35,.5,.5,.5,.55,.32,.55]                                    # radius of a ring in mm; where on its stretch each number of the key stands, at the broadest place near by
def num(ax,x,y,t,fs,z=7):
    """a number with the middle of its ink at x,y"""
    b=TextPath((0,0),t,size=fs,prop=FontProperties(family='Crimson Pro')).get_extents();k=25.4/72;ax.text(x-(b.x0+b.x1)/2*k,y-(b.y0+b.y1)/2*k,t,fontsize=fs,ha='left',va='baseline',color=INK,zorder=z);return b.width*k,b.height*k
def ring(ax,q,r=RING): ax.add_patch(Circle(q,r,facecolor='none',edgecolor='white',lw=2.5,zorder=5));ax.add_patch(Circle(q,r,facecolor='none',edgecolor=INK,lw=.85,zorder=6))
def key(ax,x,y,z,fs=12.5,gap=1.):
    for j,m in enumerate(sawn(gap/z)):
        ax.add_patch(PathPatch(compound([q*z+np.array([x,y]) for q in vec2(m)]),facecolor='white',edgecolor=INK,lw=.9,zorder=2,joinstyle='round'))
        D=cv2.distanceTransform(m,cv2.DIST_L2,5);c=px(mid(A7[j],AT[j])[None])[0].astype(int);R=int(.03*s);w=D[c[1]-R:c[1]+R,c[0]-R:c[0]+R];b,a=np.unravel_index(w.argmax(),w.shape);q=np.array([(a+c[0]-R-pad)/s-.5,.5-(b+c[1]-R-pad)/s]);W,H=num(ax,*(q*z+np.array([x,y])),str(j+1),fs);print('key',j+1,'room',round(float(w.max())/s*z-np.hypot(W,H)/2,2),'mm between the number and the line')
def newlimb(j,m):
    d=cv2.morphologyEx(((m>0)&(less==0)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));_,l,st,_=cv2.connectedComponentsWithStats(d);return (l==st[1:,4].argmax()+1).astype(np.uint8)
def one(ax,M,j,x,y,z,nx=.36,ny=.43):
    m,line,F=M[j];o=np.array([x,y]);ax.add_patch(PathPatch(compound([q*z+o for q in vec(m)]),facecolor=INK if len(F)>2 else GREY,edgecolor='none',zorder=2))
    for p in A7+[line]: q=p*z+o;ax.plot(q[:,0],q[:,1],color='white',lw=.9,solid_capstyle='round',zorder=4)
    if 'outline' in ARG: ax.add_patch(PathPatch(compound([q*z+o for q in vec(newlimb(j,m))]),facecolor='white',edgecolor=INK if len(F)>2 else GREY,lw=.9,zorder=4.5))
    for a,_ in F.values(): ring(ax,a*z+o)
    num(ax,x+nx*z,y+ny*z,str(j+1),17)
if __name__=='__main__':
    M=all7();W0=141.;zk,z,ch,TOP,MID=90.,44.5,47.6,2.,1.6;yk=zk*.497;H0=TOP+2*yk+MID+2*ch-1.2;fig=page(W0,H0);ax=canvas(fig)
    key(ax,zk/2+.3,H0-TOP-yk,zk);one(ax,M,0,W0-22.7,H0-TOP-yk,z)
    for j in range(1,7): one(ax,M,j,22.7+((j-1)%3)*47.8,H0-TOP-2*yk-MID-ch*((j-1)//3+.5)+.6,z)
    out=ARG[0] if ARG else 'v12/skill/look/seven_new.pdf';print('page',W0,round(H0,1),out);fig.savefig(out);fig.savefig('v12/skill/look/'+out.split('/')[-1].replace('.pdf','.png'),dpi=110)
