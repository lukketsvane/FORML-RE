"""What a fork weighs, all kinds on one scale: pictures on rock at the left, bodies and things at the right. usage: one.py OUT [--try]   (from the folder above work; --try sets in the kind called TRY, to see that there is room)

A KIND IS ONE LINE IN THE LIST BELOW:  (name, side, weight, (lower limit, upper limit), [four pictures])
The order of the lines does not matter, the script finds each kind its place by its weight. A picture is written as one word for where it comes from and one for which it is:
  rock ID         a figure of the catalogue
  house CITY/ID   a plan
  animal KEY      an outline in ext/phylopic
  chair ID        a chair of the author's collection
  file PATH       any PNG with a black shape on white, such as ext/museum/cut/aic_100490.png
The script finds the middle line and the forks of each picture by itself, and prints the forks of every kind, so that they can be compared with the reading."""
KINDS=[
 ('Painted figures','left',.933,(.81,1.04),['rock brandberg-ap12-naib10-p131-01','rock brandberg-amis47-p281-10','rock pe-rocotuyoc-rp3-p221-m02','rock brandberg-ap10-karoab11-p252-11']),
 ('Other four-legged animals','left',.5548,(.45,.68),['rock syunik70-p349-05','rock syunik70-p382-04','rock syunik70-p376-09','rock syunik70-p237-11']),
 ('Goats','left',.3536,(.24,.45),['rock syunik70-p123-09','rock kyzyl85-p137-29','rock kyzyl85-p129-16','rock manp5-t033-05']),
 ('Ships','left',.1051,(.08,.13),['rock norway-onsoy2000-p093-02','rock shfa-122356-c69','rock hr_b61aaebae2c5_000','rock shfa-128415-c128']),
 ('Chairs','right',8.0,(3.86,17.75),['chair O60659','chair O186502','chair O371713','chair O371930']),
 # ('Name of the new kind','right',2.0,(1.2,3.4),['file ext/museum/cut/aic_100490.png','file ...','file ...','file ...']),
 ('Real mammals','right',2.928,(2.0,4.29),['animal f0192ecd-0107-4b6a-aa0e-442a45fad567','animal e191c6d0-184c-4bb5-9e49-8b354f4e0014','animal 5564fb77-490d-46af-80ab-e1e267a746c9','animal e01ad6be-4dc1-4b09-9939-423373783925']),
 ('Schools','right',.7846,(.483,1.189),['house Dublin/w631089482','house Dallas/w641764029','house Dublin/w872393525','house WashingtonDC/w67829179']),
 ('Flats','right',.1961,(.02,.595),['house WashingtonDC/w249491197','house Tehran/w312381609','house Tilburg/w279837912','house Tehran/w312381608']),
 ('Terraces','right',0,None,['house Denver/w531170363','house Cambridge/w134751731','house Denver/w531170365','house Denver/w531170364']),
]
TRY=('A new kind','right',1.6,(1.1,2.5),['file ext/museum/cut/aic_100490.png','file ext/museum/cut/aic_100712.png','file ext/museum/cut/aic_102774.png','chair O371930'])

import sys,pickle,itertools;OUT=sys.argv[1];TEST='--try' in sys.argv;sys.argv=sys.argv[:1];sys.path.insert(0,'work')
import warnings;warnings.filterwarnings('ignore')
import cv2,numpy as np
import city
from fig_alive import medial,photo,raster,chair,SIZE
from others import organism,fitbox
from draw import page,canvas,compound,PathPatch,INK
if TEST: KINDS=KINDS+[TRY]
GREY='#8a8a8a';SOFT='#c4c4c4';W=141.
SIZES=np.arange(13,8.9,-.5);MAXH=194 # longest side of a figure: the largest that keeps the plate under MAXH mm
XC=W/2;AX=5.                        # the middle of the numbers, and from there to each hairline axis
LANE=(2.1,4.5,6.9);NEAR=9.2             # from the axis to the bars, and to the near end of a kind's rule
U=16.6;TOP=22.;LOW=1/41;BREAK=9.5   # mm for twice as much; the ends of the scale; from the low end down to nought
HEAD,UNDER,GAP,CLEAR=4.4,1.7,4.2,1.4   # room over the rule for the name, under it before the figures, between two kinds, and to the line of the count
CITY={}
def load(s):
    how,i=s.split(' ',1)
    if how=='rock': return photo(i)
    if how=='animal': return organism(f'ext/phylopic/{i}.png')
    if how=='chair': return raster([np.asarray(p,float)*[1,-1] for p in chair(i)],SIZE)
    if how=='file': m=(cv2.imread(i,0)<128).astype(np.uint8);y,x=np.nonzero(m);return m if m.shape==(SIZE,SIZE) and max(np.ptp(x),np.ptp(y))>SIZE-20 else fitbox(m)
    c,i=i.split('/')
    if c not in CITY: CITY[c]={r['id']:np.asarray(r['xy'],float) for r in pickle.load(open(f'city/read/{c}.pkl','rb'))['read']}
    q=CITY[c][i];_,(w,h),a=cv2.minAreaRect(q.astype(np.float32));a=np.radians(a if w>=h else a+90);k,s=np.cos(a),np.sin(a);return city.draw(q@np.array([[k,-s],[s,k]]))
class Fig:
    def __init__(f,s):
        f.s=s;f.E,f.P,A=medial(load(s));f.two={v for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2 for v in A[u] if len(A[v])==1};f.forks=len(f.two)//2;f.limbs=sum(len(v)==1 for v in A.values());X=np.vstack(f.P);f.mid=(X.min(0)+X.max(0))/2;f.tall=np.ptp(X[:,1])
    def draw(f,ax,x,y):
        """middle at x, y"""
        c=np.array([x,y])-f.mid*S;ax.add_patch(PathPatch(compound([p*S+c for p in f.P]),facecolor=SOFT,edgecolor='none',zorder=3))
        for u,v,e in f.E: e=e*S+c;b=u in f.two or v in f.two;ax.plot(e[:,0],e[:,1],color=INK if b else GREY,lw=2.1 if b else 1.25,solid_capstyle='round',solid_joinstyle='round',zorder=6 if b else 5)
class Kind:
    def __init__(k,name,side,w,lim,pics): k.name,k.side,k.w,k.lim=name,side,w,lim;k.F=[Fig(p) for p in pics];k.y=Y(w);k.txt='0' if w==0 else f'{w:.2f}'.lstrip('0');k.g=-1 if side=='left' else 1
    @property
    def h(k): return max(f.tall for f in k.F)*S
def Y(v): return Y(LOW)-BREAK if v==0 else np.log2(v)*U      # the line of the count is y = 0
def level(t,d,first):
    """places from a wall outwards, as near to t as may be, d[i] at least between i and i+1, the first at least `first` from the wall"""
    c=np.r_[0,np.cumsum(d)];B=[]
    for x in np.asarray(t,float)-c:
        B.append([x,1])
        while len(B)>1 and B[-2][0]>B[-1][0]: a,n=B.pop();b,m=B.pop();B.append([(a*n+b*m)/(n+m),n+m])
    return np.maximum(np.concatenate([[x]*n for x,n in B]),first)+c
def place(K):
    """the height of each kind's rule: over the line for kinds over 1, under it for the others"""
    a=sorted([k for k in K if k.w>1],key=lambda k:k.w);b=sorted([k for k in K if k.w<=1],key=lambda k:-k.w);B=UNDER
    if a:
        for k,r in zip(a,level([k.y for k in a],[HEAD+GAP+B+q.h for q in a[1:]],a[0].h+B+(4.8 if a[0].side=='left' else CLEAR))): k.r=r   # at the left the words "the count" need room under the figures
    if b:
        for k,r in zip(b,level([-k.y for k in b],[B+k.h+GAP+HEAD for k in b[:-1]],HEAD+CLEAR)): k.r=-r
def lanes(K):
    """bars that would touch stand beside each other, and no thread runs through a bar"""
    n=len(K);span=[(Y(k.lim[0]),Y(k.lim[1])) if k.lim else (k.y-1,k.y+1) for k in K];best=None
    for L in itertools.product(range(len(LANE)),repeat=n):
        bad=0
        for i in range(n):
            for j in range(n):
                if i<j and L[i]==L[j] and min(span[i][1],span[j][1])-max(span[i][0],span[j][0])>-1.6: bad+=10
                if L[j]>L[i]:
                    x=(LANE[L[j]]-LANE[L[i]])/(NEAR-LANE[L[i]]);y=K[i].y+(K[i].r-K[i].y)*x
                    if span[j][0]-1.2<y<span[j][1]+1.2: bad+=5
        c=(bad,sum(L));best=(c,L) if best is None or c<best[0] else best
    print('lanes',best[0]);assert best[0][0]==0,'bars or threads run into each other: give LANE one more place'
    for k,l in zip(K,best[1]): k.lane=LANE[l]
from matplotlib.textpath import TextPath;from matplotlib.font_manager import FontProperties
def mid(pt,weight='normal',s='1',style='normal'): b=TextPath((0,0),s,size=pt,prop=FontProperties(family='Crimson Pro',weight=weight,style=style)).get_extents();return (b.y0+b.y1)/2*25.4/72
K=[Kind(*k) for k in KINDS];SIDE={s:[k for k in K if k.side==s] for s in ('left','right')}
for S in SIZES:
    for s in SIDE.values(): place(s)
    top=max(Y(TOP),max(k.r+HEAD for k in K))+3.4+3.6;bot=min(k.r-UNDER-k.h for k in K)-.4;H=top-bot
    if H<=MAXH: break
for s in SIDE.values(): lanes(s)
print('figures %.1f mm, height %.1f mm'%(S,H),'over the line %.1f, under it %.1f'%(top,-bot))
fig=page(W,H);ax=canvas(fig);ax.set_ylim(bot,top)
# the scale
for g in (-1,1):
    x=XC+g*AX;ax.plot([x,x],[Y(LOW),Y(TOP)],color=INK,lw=.35,zorder=2);ax.plot([x]*5,np.linspace(Y(LOW)-1.6,Y(0)+1.9,5),'o',ms=.7,color=INK,mew=0,zorder=2)
    for v in [2.**i for i in range(-5,5)]+[0]:
        if v!=1: ax.plot([x,x-g*.9],[Y(v)]*2,color=INK,lw=.35,zorder=2)
for v,t in [(2.**i,f'1/{2**-i}' if i<0 else str(2**i)) for i in range(-5,5)]+[(0,'0')]: ax.text(XC,Y(v)-mid(*((14,'semibold') if v==1 else (9.5,))),t,fontsize=14 if v==1 else 9.5,weight='semibold' if v==1 else 'normal',ha='center',va='baseline',zorder=4)
# the count
for a,b in ((0,XC-AX),(XC+AX,W)): ax.plot([a,b],[0,0],color=INK,lw=1.3,solid_capstyle='butt',zorder=7.5)
ax.text(0,1.15,'the count',fontsize=10.5,style='italic',va='baseline')
for v,s in ((16,'more forks'),(LOW,'fewer forks')): ax.text(XC-AX-1.6,Y(v)-mid(10.5,s='o',style='italic')-(0 if v>1 else 2.2),s,fontsize=10.5,style='italic',va='baseline',ha='right',zorder=4)
ax.text(XC,top-.4,'a fork weighs',fontsize=10.5,style='italic',va='top',ha='center')
for x,t,a in ((.5,'pictures on rock','left'),(W,'bodies and things','right')): ax.text(x,top-.4,t,fontsize=10.5,style='italic',va='top',ha=a)
# the kinds
for k in K:
    X=lambda d:XC+k.g*(AX+d);far=XC+k.g*W/2
    if k.lim: ax.plot([X(k.lane)]*2,[Y(v) for v in k.lim],color=GREY,lw=2.4,solid_capstyle='butt',zorder=7)
    ax.plot([X(k.lane)],[k.y],'o',ms=6.6,color=INK,mew=0,zorder=8)
    ax.plot([X(k.lane),X(NEAR),far],[k.y,k.r,k.r],color=INK,lw=.35,solid_joinstyle='round',zorder=2)
    a=ax.text(X(NEAR),k.r+1.15,k.name if k.g>0 else k.txt,fontsize=10.8,style='normal' if k.g>0 else 'italic',ha='left' if k.g>0 else 'right',va='baseline',zorder=9);fig.canvas.draw();b=a.get_window_extent().transformed(ax.transData.inverted())
    ax.text(b.x1+1.7 if k.g>0 else b.x0-1.7,k.r+1.15,k.txt if k.g>0 else k.name,fontsize=10.8,style='italic' if k.g>0 else 'normal',ha='left' if k.g>0 else 'right',va='baseline',zorder=9)
    for j,f in enumerate(k.F): f.draw(ax,min(X(NEAR),far)+S/2+.5+j*(W/2-AX-NEAR-S-1)/max(1,len(k.F)-1),k.r-UNDER-(k.h/2 if k.F[0].s.startswith('house') else k.h-f.tall*S/2))
    print(f'{k.name:28s} {k.txt:5s} at {k.y:6.1f} rule {k.r:6.1f} moved {k.r-k.y:5.1f}  figures {k.h:4.1f} high  limbs',[f.limbs for f in k.F],'forks',[f.forks for f in k.F])
fig.savefig(OUT+'.pdf')
