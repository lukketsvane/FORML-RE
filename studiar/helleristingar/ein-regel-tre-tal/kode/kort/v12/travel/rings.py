"""One ship and the earth round it, for page 57, a right-hand page. In the middle the ship of the cover. Then the others of its own sheet, then figures with seven limbs from within 400 km, then figures with seven limbs from the rest of the earth, by lot, each ring in the order of true directions.
Black: a ship. Dark grey: anything else with the form of the ship. Pale grey: the other form. Everything is filled.
The same lot as v11/rings.py; the ring is .92 of its size, moved away from the spine. Two things so that the tones hold in print: a tracing the program read as solid is solid here too, and no line is thinner than LEAST on paper.
usage: rings.py"""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from base import *;from draw import *
from fig_people import light,solid
from matplotlib.patches import Circle
import cv2
from geom import raster
from skel2 import body
LEAST=.15   # mm
def drawn(f):
    """the silhouette as the program read it, with few points, and how thick its lines are on average, both with the longest side 1"""
    P=light(f,.004,.0002);O=outline(f);s=496.;px=lambda p:np.round((np.c_[p[:,0]*s,-p[:,1]*s]+256)*16).astype(np.int32);g=np.zeros((512,512),np.uint8);[cv2.fillPoly(g,[px(p)],1,shift=4) for p in O]
    e=np.zeros((512,512),np.uint8);cv2.fillPoly(e,[px(p) for p in O],1,shift=4);b=body(e,2)[0][12:-12,12:-12]
    if b.sum()>1.25*g.sum():   # shut by the program across a gap of a pixel or two, and so filled
        P=P+[cv2.approxPolyDP(c,1.5,True)[:,0].astype(float)@np.diag([1,-1])/s+[-256/s,256/s] for c in cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]];g=np.maximum(g,b);print('filled as read',f)
    return P,2*g.sum()/sum(cv2.arcLength(c,True) for c in cv2.findContours(g,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0])/s
D=pd.read_parquet('work/D.parquet');ME=63776;OUT=set(json.load(open('v11/rings_out.json')));BOAT=set(json.load(open('v11/rings_boats.json')))
c=D['c1.0']==D.cub_t33;sheet=D[D.id.str.contains('14311224')&D.k_t33.between(5,12)&~D.dup&usable(D)&c&(D.i!=ME)&~D.i.isin([63764,63761])].sort_values('i')
U=D[usable(D)&~D.dup&D.lat.notna()&(D.k_t33==7)&c&(D.i!=ME)].copy();me=D.set_index('i').loc[ME];U['row']=U.cub_t33==me.cub_t33;T=(59.06,11.42);r=np.radians
h=np.sin((r(U.lat)-r(T[0]))/2)**2+np.cos(r(T[0]))*np.cos(r(U.lat))*np.sin((r(U.lon)-r(T[1]))/2)**2;U['km']=12742*np.arcsin(np.sqrt(h));U['a']=np.arctan2(np.sin(r(U.lon)-r(T[1]))*np.cos(r(U.lat)),np.cos(r(T[0]))*np.sin(r(U.lat))-np.sin(r(T[0]))*np.cos(r(U.lat))*np.cos(r(U.lon)-r(T[1])))
U['cat']=U.mclass.str.contains('ship|boat')&~U.mclass.str.contains('\\?');U['ring']=np.where(U.km<=400,1,2)
W,H=165,239;Z=.92;C=np.array([84.6,135.5]);sp=6.2*Z;RAD={1:[27.8*Z,34.*Z,40.2*Z],2:[50.6*Z,56.9*Z,63.2*Z,69.5*Z,75.8*Z]};LINE=[12.6*Z,23.*Z,45.4*Z];DARK,PALE='#737373','#b3b3b3'   # 55 and 30 of 100 black
def pick(b,n): q=U[U.ring==b].sample(frac=1,random_state=1);return q[~q.i.isin(OUT)].head(n)
BOX=[];NUMBER={'zaika12-p006-21':(-.09,-.28,.045,-.18),'hr_92247fa49d13_004':(-.385,-.42,-.3,-.3)}   # where a printed number stands beside the figure; it is not drawn
def number(f,p): b=next((b for n,b in NUMBER.items() if f.endswith(n)),None);return b is not None and (p.min(0)>=b[:2]).all() and (p.max(0)<=b[2:]).all()
def put(ax,f,x,y,w,h,color,fine=False):
    P,t=(outline(f),1) if fine else drawn(f);P=[p for p in P if not number(f,p)];X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(w/(hi-lo)[0],h/(hi-lo)[1]);pen=max(0,LEAST-t*s);Q=[(p-(lo+hi)/2)*s+[x,y] for p in P]
    ax.add_patch(PathPatch(solid(Q),facecolor=color,edgecolor=color if pen else 'none',lw=pen/25.4*72,joinstyle='round',zorder=3));V=np.vstack(Q);BOX.append((*(V.min(0)-pen/2),*(V.max(0)+pen/2),f,color,pen))
N={b:[int(2*np.pi*x/sp) for x in R] for b,R in RAD.items()}
if __name__=='__main__':
    fig=page(W,H);ax=canvas(fig);[ax.add_patch(Circle(C,l,facecolor='none',edgecolor='#a8a8a8',lw=.45,zorder=1)) for l in LINE];put(ax,me.id,*C,20*Z,14*Z,INK,fine=True);n=len(sheet)
    for i,f in enumerate(sheet.itertuples()): a=2*np.pi*(i+.5)/n;put(ax,f.id,*(C+17.8*Z*np.array([np.sin(a),np.cos(a)])),7.4*Z,7.4*Z,INK)
    F={}
    for b,R in RAD.items():
        q=pick(b,sum(N[b]));rng=np.random.default_rng(1);q=q.assign(r=rng.permutation(np.repeat(range(len(R)),N[b])));q['boat']=q.i.isin(BOAT);F[b]=dict(all=len(q),row=int(q.row.sum()),boats=int(q.boat.sum()),boats_in_a_row=int((q.boat&q.row).sum()),dark=int((q.row&~q.boat).sum()),pale=int((~q.row&~q.boat).sum()))
        for j,x in enumerate(R):
            g=q[q.r==j].sort_values('a');m=len(g)
            for i,f in enumerate(g.itertuples()): a=2*np.pi*(i+.5)/m-np.pi;p=C+x*np.array([np.sin(a),np.cos(a)]);put(ax,f.id,*p,sp*.95,sp*.95,INK if f.boat else DARK if f.row else PALE)
    B=np.array([b[:4] for b in BOX]);print(json.dumps(F),'on the sheet',n);print('with a wider pen',(pd.Series([b[6] for b in BOX])>0).sum(),'at most',round(max(b[6] for b in BOX),2),'mm');print('nearest the spine %.1f mm, the outer edge %.1f mm, the top %.1f mm, lowest %.1f mm down the page'%(B[:,0].min(),W-B[:,2].max(),H-B[:,3].max(),H-B[:,1].min()))
    fig.savefig('g12/new/rings.pdf');json.dump(F,open('v12/travel/rings_facts.json','w'));pd.DataFrame(BOX,columns=['x0','y0','x1','y1','id','c','pen']).to_csv('v12/travel/rings_boxes.csv',index=False)
