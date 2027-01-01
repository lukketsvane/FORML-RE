"""Water finds its level. A trough as broad as the page. Every form has a stretch of the floor as broad as the count makes it common, rows at the left, then three forks, four, five, six.
Figures are poured in, each over the stretch of its own form. If the count has its way they lie level. Grey: the level.
usage: level.py pack kind seconds size | level.py page | level.py cover.   size: page (141 mm broad, level at 27) or cover (150, 66)"""
import sys;sys.path[:0]=['work','v11','v11/piles']
from heap import *;from packing import *;import heap
from scipy.ndimage import gaussian_filter1d
heap.CACHE='v11/level/_shapes.pkl'
HERE='v11/level/';SEED=3;LOW=['pilbara-gallery-hill-p127-m002'];RULE={LOW[0]:(294,[233,234])};SIZE={'page':(141.,27.,2.8,11,.32),'cover':(150.,66.,4.5,6,.55)}
people=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])&Q.k.between(8,12)];NEED=people.k.value_counts().sort_index().to_dict();N=len(people)
def crowd(kind):
    """all the people there are with eight to twelve limbs, clear and named; of the others as many with each number of limbs, by lot"""
    if kind=='people': return people
    c={'ships':'bronze_age_ship','goats':'caprid','four':'quadruped_other'}[kind];q=Q[Q.mclass==c];o=[]
    for k,n in NEED.items():
        z=q[q.k==k];o.append(z.sample(min(n,len(z)),random_state=SEED))
        if len(z)<n: y=Q[(Q.catalogue==c)&(Q.k==k)&~Q.id.isin(z.id)];print(kind,k,'lacks',n-len(z),'; where the catalogue alone has the name',len(y));o.append(y.sample(min(n-len(z),len(y)),random_state=SEED))
    return pd.concat(o)
def surface(q,W0,LEVEL,blur):
    """height of the crowd over every point of the floor, and the stretch that belongs to each figure. Near the right wall the stretches are narrower than a figure, so the height is evened out over a figure's breadth"""
    gx=np.linspace(0,W0,int(W0*20)+1);u=gx/W0;r=np.zeros_like(gx);lo,hi=[],[]
    for k,c in zip(q.k,q.pairs): s,e=place(k,c);r+=((u>=s)&(u<e+1e-9))/(e-s);lo.append(W0*s);hi.append(W0*e)
    end=u>1-7/W0;r[end]=r[end].mean();return gx,gaussian_filter1d(LEVEL*r/len(q),blur*20,mode='nearest'),np.array(lo),np.array(hi),LEVEL*W0/N
def pack(kind,sec,size):
    W0,LEVEL,blur,px,gap=SIZE[size];q=crowd(kind);rng=np.random.default_rng(5);gx,HH,lo,hi,a=surface(q,W0,LEVEL,blur);n=len(q);print(kind,n,'forks',np.bincount(q.pairs)[2:].tolist(),'highest',round(HH.max(),1),'level',LEVEL,flush=True)
    F=[shape(d,kind) for d in q.id];TOP=HH.max()+5;XO=14.;x,y=np.meshgrid((np.arange(int((W0+2*XO)*px))+.5)/px-XO,TOP-(np.arange(int(TOP*px))+.5)/px);R=((y<np.interp(x,gx,HH))&(x>0)&(x<W0)).astype(np.uint8)
    RH={'people':1.17,'goats':1.02,'ships':.68,'four':1.}[kind]*a**.5;L=lines(gx,HH,n,RH);w=np.array([min(S[1]/S[2],2.) for S in F]);s,ln,miss=seat(L,lo,hi,w,rng,3000);XY=np.concatenate([np.c_[l+(np.arange(m)+.5)*(r-l)/m,np.full(m,TOP-(y0+RH/2))] for l,r,y0,m in L])
    for f in np.flatnonzero(q.id.isin(LOW)):     # cut off by the edge of its own tracing: it lies at the bottom, where nobody takes it for a fault in the print
        p=int(np.flatnonzero(s==f)[0]);j=max((j for j in range(n) if lo[f]-.3<=XY[j,0]<=hi[f]+.3 and lo[s[j]]-.3<=XY[p,0]<=hi[s[j]]+.3),key=lambda j:XY[j,1]);s[p],s[j]=s[j],s[p]
    b=np.empty((n,2));b[s]=XY
    C=Crowd(R,px,[S[0] for S in F],b+[XO,0],lo-1.+XO,hi+1.+XO,a,rng,gap=gap,reach=1. if size=='page' else 2.,soft=.55 if size=='page' else 1.,edge=.6 if size=='page' else 1.,tilt=np.radians(8));xy,sz,th=C.run(sec,every=25);pickle.dump(dict(id=q.id.tolist(),k=q.k.tolist(),pairs=q.pairs.tolist(),xy=xy-[XO,0],size=sz,th=th,TOP=TOP,gx=gx,HH=HH,a=a,shapes=F),open(HERE+f'{kind}_{size}.pkl','wb'));print(kind,'longest side, mm',np.round(np.percentile(sz,[0,5,50,95,100]),1))
def step(f):
    """how long the steps are in an outline that was traced in steps of a pixel, as a part of the figure's length; nought for the others (draw.soft)"""
    from draw import outline
    O=outline(f);e=np.vstack([np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O]);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=e.min(1)<1e-3*l;return np.percentile(l[flat],10)/np.ptp(np.vstack(O),0).max() if l[flat].sum()/l.sum()>=.6 else 0
def smooth(P,px):
    """the same outline without the steps"""
    o=[]
    for p in P:
        q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=np.arange(0,s[-1],px/4)
        if len(t)>36: o.append(np.c_[[gaussian_filter1d(np.interp(t,s,q[:,i]),5.,mode='wrap') for i in (0,1)]].T[::2])
    return o or P
def apart(g,W0,margin=.7,gap=.28,steps=600):
    """The packing knows a wall only by the middle of a figure, so some stand through one. They are moved in, and their neighbours on from them, until no two touch. Gives the outlines where they come to lie."""
    from shapely.geometry import Polygon;from shapely.ops import unary_union,nearest_points;from shapely.affinity import translate
    A,B,rough=[],[],0
    for f,S,(X,Y),sz,t in zip(g['id'],g['shapes'],g['xy'],g['size'],g['th']):
        c,s=np.cos(t),np.sin(t);P=[p@np.array([[c,s],[-s,c]]) for p in S[0]];V=np.vstack(P);m=(V.min(0)+V.max(0))/2;P=[(p-m)*sz+[X,g['TOP']-Y] for p in P];px=step(f)*sz;P=smooth(P,px) if px>.06 else P;rough+=px>.06;A.append(P);B.append(unary_union([Polygon(p).buffer(0) for p in P if len(p)>3]).simplify(.03))
    E=np.array([b.bounds for b in B]);d=np.zeros((len(B),2))
    def wall(i): l=E[i]+np.r_[d[i],d[i]];d[i]+=[max(margin-l[0],0)-max(l[2]-(W0-margin),0),max(margin*.6-l[1],0)]
    for i in range(len(B)): wall(i)
    near=[(i,j) for i in range(len(B)) for j in range(i+1,len(B)) if E[i,0]<E[j,2]+3 and E[j,0]<E[i,2]+3 and E[i,1]<E[j,3]+3 and E[j,1]<E[i,3]+3];first=None
    for n in range(steps):
        T=[translate(b,*v) for b,v in zip(B,d)];f=np.zeros_like(d);hit=0
        for i,j in near:
            e=T[i].distance(T[j])
            if e>=gap: continue
            hit+=e<gap*.6
            if e>1e-6: a,b=nearest_points(T[i],T[j]);u=np.array([b.x-a.x,b.y-a.y])/e;w=(gap-e)/2+.01
            else: o=T[i].intersection(T[j]);u=np.array([T[j].centroid.x-T[i].centroid.x,T[j].centroid.y-T[i].centroid.y]);u=u/max(np.hypot(*u),1e-9);w=min(.06+.25*o.area**.5,.3)
            f[i]-=u*w;f[j]+=u*w
        first=hit if first is None else first
        if not hit: break
        d+=f
        for i in range(len(B)): wall(i)
    print('without their steps',rough,'| closer than they may be, before',first,'after',hit,'in',n,'steps; moved at most %.1f mm, middle one %.2f'%(np.hypot(*d.T).max(),np.median(np.hypot(*d.T))));return [[(np.delete(p,RULE[f][1],0) if f in RULE and len(p)==RULE[f][0] else p)+v for p in P] for f,P,v in zip(g['id'],A,d)]      # without the printed rule that touches one elbow
def figures(ax,g,x0,y0,W0,color=INK,z=3,margin=.7):
    """the packed crowd; nobody goes through a wall or the floor, and nobody touches"""
    for P in apart(g,W0,margin): ax.add_patch(PathPatch(solid([p+[x0,y0] for p in P]),facecolor=color,edgecolor='none',zorder=z))
def load(size): return {n:pickle.load(open(HERE+f'{n}_{size}.pkl','rb')) for n in ('people','goats','ships') if os.path.exists(HERE+f'{n}_{size}.pkl')}
def out(fig,name,dpi=130): fig.savefig(f'v11/figs/{name}.pdf');fig.savefig(f'v11/figs/{name}.png',dpi=dpi);print(name,os.path.getsize(f'v11/figs/{name}.pdf')//1000,'kB')
WATER='#d9d9d9'
if __name__=='__main__':
    if sys.argv[1]=='pack': pack(sys.argv[2],float(sys.argv[3]),sys.argv[4])
    if sys.argv[1]=='page':
        G=load('page');W0,LEVEL=SIZE['page'][:2];tall={n:max(LEVEL,G[n]['HH'].max()) for n in G};LAB=7.5;GAP=LAB+3;H=sum(tall.values())+2*GAP+LAB+1.;fig=page(W0,H);ax=canvas(fig);y=.6;print({n:round(float(v),1) for n,v in tall.items()},'page',round(float(H),1))
        for n in ('ships','goats','people'):
            g=G[n];ax.fill_between([0,W0],y,y+LEVEL,color=WATER,lw=0,zorder=0);figures(ax,g,0,y,W0);w=y+tall[n]+2
            ax.plot([.25,.25,W0-.25,W0-.25],[w,y,y,w],color=INK,lw=.9,solid_joinstyle='miter',zorder=5);ax.text(W0/2 if n=='people' else W0-3,y+tall[n]+(2.2 if n=='people' else -4),n.capitalize(),fontsize=12.5,ha='center' if n=='people' else 'right',va='bottom',style='italic');y+=tall[n]+GAP
        out(fig,'level',160)
    if sys.argv[1]=='cover':
        G=load('cover');W0,LEVEL=SIZE['cover'][:2]
        for n,name in (('people','cover_front'),('ships','cover_back')):
            H=LEVEL+18 if n=='people' else float(G[n]['HH'].max())+3;fig=page(W0,H);ax=canvas(fig);ax.fill_between([0,W0],.3,LEVEL+.3,color=WATER,lw=0,zorder=0);figures(ax,G[n],0,.3,W0);ax.plot([0,W0],[.3,.3],color=INK,lw=.9,zorder=5);print(n,round(H,1));out(fig,name,110)
