"""Where the clear figures come from. Every dot is a place (one degree by one), as large as the number of clear figures with six to twelve limbs from there. Round the map one figure from each of thirteen places. The land is Natural Earth, 1:110 million."""
import sys,json;sys.path.insert(0,'work')
from base import *;from draw import *;import numpy as np
from matplotlib.path import Path as MP;from matplotlib.patches import PathPatch,Circle
D=pd.read_parquet('work/D.parquet').set_index('i');U=D[usable(D)&~D.dup];C=U[U.k_t33.between(6,12)&(U['c1.0']==U.cub_t33)].copy()
def earth(lon,lat):
    A=(1.340264,-.081106,.000893,.003796);t=np.arcsin(np.sqrt(3)/2*np.sin(np.radians(lat)));l=np.radians(np.asarray(lon,float)-11)
    return 2*np.sqrt(3)*l*np.cos(t)/(3*(9*A[3]*t**8+7*A[2]*t**6+3*A[1]*t**2+A[0])),A[3]*t**9+A[2]*t**7+A[1]*t**3+A[0]*t
W=141;top,bot=27.,28.5;s=W/(2*2.7066);y0=earth(0,-56)[1]*s;y1=earth(0,77)[1]*s;H=y1-y0+top+bot-7;cy=bot-4.5-y0
def P(lon,lat): x,y=earth(lon,lat);return W/2+x*s,cy+y*s
T=json.load(open('atlas/package/land-110m.json'));k,o=T['transform']['scale'],T['transform']['translate'];ARC=[np.cumsum(np.array(a,float),0)*k+o for a in T['arcs']]
def ring(r): return np.vstack([ARC[a] if a>=0 else ARC[~a][::-1] for a in r])
def polygons(g):
    if g['type']=='GeometryCollection': return [p for q in g['geometries'] for p in polygons(q)]
    return [g['arcs']] if g['type']=='Polygon' else list(g['arcs'])
fig=page(W,H);ax=canvas(fig)
for p in polygons(T['objects']['land']):
    V,K=[],[]
    for r in p:
        q=ring(r)
        if q[:,1].max()<-58: continue
        # a land that runs over the edge of the map is cut there
        L=q[:,0]
        if L.max()-L.min()>300: L=np.where(L<-160,L+360,L)
        L=np.where(L-11>180.5,180+11,L);x,y=P(np.clip(L,-169,191),q[:,1]);V+=list(zip(x,y));K+=[MP.MOVETO]+[MP.LINETO]*(len(x)-2)+[MP.CLOSEPOLY]
    if V: ax.add_patch(PathPatch(MP(V,K),facecolor='#e3e3e3',edgecolor='none',zorder=1))
# places whose dots would touch are drawn as one dot, in their middle
g=[[r.n,*P(r.lon,r.lat)] for _,r in C.dropna(subset=['lat']).groupby([C.lat.round(1),C.lon.round(1)]).agg(n=('id','size'),lat=('lat','mean'),lon=('lon','mean')).iterrows()];R=lambda n:.092*np.sqrt(n)+.18;places=len(g)
while True:
    B=min(((np.hypot(a[1]-b[1],a[2]-b[2])-.8*(R(a[0])+R(b[0])),i,j) for i,a in enumerate(g) for j,b in enumerate(g[:i])),default=(1,))
    if B[0]>=0: break
    a,b=g.pop(B[1]),g.pop(B[2]);n=a[0]+b[0];g.append([n,(a[0]*a[1]+b[0]*b[1])/n,(a[0]*a[2]+b[0]*b[2])/n])
for n,x,y in g: ax.add_patch(Circle((x,y),R(n),facecolor=INK,edgecolor='white',lw=.35,zorder=5))
UP=[('Owens Valley\nCalifornia',84661,13),('Vingen\nNorway',16139,38),('Bohuslän\nSweden',40279,59),('Alta\nNorway',21056,80.5),('The Altai\nRussia',74111,103),('Lower Amur\nRussia',53766,127)]
DN=[('Marcará\nPeru',46552,16),('Valcamonica\nItaly',54647,41),('Brandberg\nNamibia',61863,60.5),('Syunik\nArmenia',90309,80.5),('Upper Indus\nPakistan',35929,101.5),('Port Hedland\nAustralia',91848,125)]
for row,up in ((UP,1),(DN,0)):
    for n,i,x in row:
        d=D.loc[i];yf=H-8.2 if up else 16.2;figure(ax,d.id,x,yf,14.2);a,b=n.split('\n');ty=yf-9.9 if up else yf-10.2
        ax.text(x,ty,a,fontsize=8.6,ha='center',va='center');ax.text(x,ty-3.4,b,fontsize=8.6,ha='center',va='center',style='italic',color='#6b6b6b');X,Y=P(d.lon,d.lat);ax.plot([x,X],[ty-5.4 if up else yf+8.,Y],color='#8a8a8a',lw=.5,zorder=4);print(n.replace('\n',', '),i,d.country,d.site,d.mclass)
print('places',places,'dots',len(g),'figures on the map',int(sum(a[0] for a in g)),'without a place',int(C.lat.isna().sum()),'| height',round(H,1));fig.savefig('work/figs/where.pdf');fig.savefig('work/figs/where.png',dpi=170)
