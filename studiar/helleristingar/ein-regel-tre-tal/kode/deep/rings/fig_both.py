"""The wheels and the nests of all the rocks, both halves, sorted by eye. Two full pages."""
import sys;sys.argv[0]='fig'
from fig_nests import *
from lib import *
from matplotlib.path import Path
import cv2
from read import raster
also_atlas();DPI=dict(dpi=170)
W=pd.read_pickle('deep/rings/W_both.pkl');N=pd.read_pickle('deep/rings/N_both.pkl')
A0='chile-hurtado-1999-p22-m012 fg_893636824ec1_new-shfa-112835-c70 hr_9ea415bd47c5_005 mallery-1893-fig116-double-ring-2 ph62-p095-m022 us-steward29-p071-m01 valc-sc3-p060-m11 valc-sc8-p036-m09 amur71-p191-02 iberia-cabre15-p081-m07 syunik70-p385-08 na-mallery1893-p745-m01 amur71-p274-06 fg_a6d66848ef42_new-leirfall-iii-c-184'.split()
w1=pd.read_csv('deep/rings/w1.csv');A1=list(w1.id[[0,1,14,48,51,58,60,61,62,66,67,120,159,168,169,189,190,192,193]])   # no wheels: numbers, rings, faces, grids, a spiral, stripes
v=W[(W.n>1)&~W.id.isin(A0+A1+list(AVOID))].copy()
def cutw(i):
    P=[p for s in paths()[i][1:] for p in polys(s)];B=max(P,key=lambda p:abs(area(p)));b=Path(B);K=[p for p in P if p is B or (b.contains_point(p.mean(0)) and np.ptp(p,0).max()>.02*np.ptp(B,0).max())];K=P if i=='na-mallery1893-p105-m06' else K;lo,hi=np.min([p.min(0) for p in K],0),np.max([p.max(0) for p in K],0);return [mild(p-(lo+hi)/2)/(hi-lo).max()*[1,-1] for p in K]
def dark(i):
    im=raster([p for s in paths()[i][1:] for p in polys(s)]);C,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);return im.sum()/max(map(cv2.contourArea,C))
v['ink']=v.id.map(dark);c=v.groupby(['half','n']).size().unstack(fill_value=0);print(c.to_string());t=v.n.value_counts().sort_index();print(t.to_dict(),'three spokes or more',int(t[t.index>2].sum()),'four',int(t[4]))
def wheels():
    n=20;L=7.4;c=(141-L)/n;R=c*1.005;G={k:g.sort_values('ink') for k,g in v.groupby('n')};R1=[[2],[3],[4],[5],[6,7],[8],[10,12]];rows=sum(-(-len(G[r[0]])//n) for r in R1);H=rows*R+(len(R1)-1)*1.3+.3;f=page(141,H);ax=canvas(f);y=H-.1
    def put(g,x0,y0):
        for i,t in enumerate(g.itertuples()): ax.add_patch(PathPatch(compound([p*c*.9+np.array([x0+(i%n+.5)*c,y0-(i//n+.5)*R]) for p in cutw(t.id)]),facecolor=INK,edgecolor=INK,lw=.08))
    for r in R1:
        ax.text(0,y-R/2,str(r[0]),fontsize=12,va='center',ha='left');put(G[r[0]],L,y)
        if len(r)>1: x=L+(len(G[r[0]])+1.6)*c;ax.text(x-1.2,y-R/2,str(r[1]),fontsize=12,va='center',ha='right');put(G[r[1]],x,y)
        y-=-(-len(G[r[0]])//n)*R+1.3
    print('wheels',H);f.savefig('deep/rings/figs/wheels2.pdf');f.savefig('deep/rings/figs/wheels2.png',**DPI)
n1=pd.read_csv('deep/rings/n1.csv');n0=pd.read_csv('deep/rings/n0.csv')
OUT=DROP+list(n1.id[[36,43,72,75,82,84,85,93,96,104,107,114,116,117,124,125,126,128,131,132,133,134,135,137,138,139,141,142]])   # frames, knots, nets, outlines of stones, a head, a disc of print, one picture that stands in two books (114)
LINE=list(n0.id[[36,59,111]])+list(n1.id[[38,44,60,95,97,108]]);BOTH=list(n1.id[[69,120,129]])   # rings in rings with a gap in one of them; flowers and a ring of cups about a ring
q=N[~N.id.isin(OUT+list(AVOID))].copy();q['kind']=[('line' if i in LINE else 'both' if i in BOTH else k) for i,k in zip(q.id,q.kind)]
print('by the program',N.groupby([N.n.clip(upper=4),'kind']).size().to_dict());print('by eye',q.groupby([q.n.clip(upper=4),'kind']).size().to_dict())
def nests():
    z=q.sort_values(['n','code'],kind='stable');a3,b3=z[(z.n==3)&(z.kind=='line')],z[(z.n==3)&(z.kind=='side')];a4,b4,c4=[z[(z.n>3)&(z.kind==k)] for k in ('line','side','both')];ex=round(sum(orders(k)[2] for k in z.n[z.n>3]));print('three',len(a3),len(b3),'four or more',len(a4)+len(b4)+len(c4),'one in another',len(a4),'side by side',len(b4),'both',len(c4),'by the count',ex)
    n=20;c=141/n;R=c*.985;g=6.;m=n//2;r3=-(-max(len(a3),len(b3))//m);rows=r3+sum(-(-k//n) for k in (len(a4),len(b4),ex));H=rows*R+4*g+.3;f=page(141,H);ax=canvas(f);y=[H-.1]
    def put(z,x0,per,y0):
        for i,t in enumerate(z.itertuples()): ax.add_patch(PathPatch(compound([p*c*.88+np.array([x0+(i%per+.5)*c,y0-(i//per+.5)*R]) for p in cut(t)]),facecolor=INK,edgecolor=INK,lw=.1))
    def head(l,r=''): y[0]-=g;ax.text(0,y[0]+1.6,l,fontsize=9.2,va='baseline');ax.text(141,y[0]+1.6,r,fontsize=9.2,ha='right',va='baseline')
    head('three, one in another','three, side by side');put(a3,0,m,y[0]);put(b3,m*c,m,y[0]);ax.plot([70.5,70.5],[y[0]-r3*R+1,y[0]-.5],color=MID,lw=.4);y[0]-=r3*R
    head('four or more, one in another');put(a4,0,n,y[0]);y[0]-=-(-len(a4)//n)*R
    head('four or more, side by side');put(b4,0,n,y[0]);y[0]-=-(-len(b4)//n)*R
    head('four or more, both')
    for i in range(len(c4),ex): ax.add_patch(Circle(((i%n+.5)*c,y[0]-(i//n+.5)*R),c*.42,facecolor='none',edgecolor='#a8a8a8',lw=.4))
    put(c4,0,n,y[0]);print('nests',H);f.savefig('deep/rings/figs/nests2.pdf');f.savefig('deep/rings/figs/nests2.png',**DPI)
if __name__=='__main__': wheels();nests()
