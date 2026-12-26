"""One form, on the whole earth, over two pages. Clear figures with seven limbs in a row, at most 24 from one country, by lot, each as near its place as there is room. The far north is drawn in as it is on a globe (the widths of Robinson's map), so that every coast ends inside the paper. Figures that the edge of a book page or of our own cutting has cut are passed over, and the next of the lot takes the place. usage: earth.py [sheet]"""
import sys,subprocess;SHEET='sheet' in sys.argv[1:];sys.path[:0]=['deep/reach','work'];sys.argv=['x']
from fig_earth import *
CUT={'chile-hurtado-1999-p41-m014','pe-nepena-p443-m32','solana-covachas-p183-m12','minateda-breuil1920-p045-m13','foppe-nadro-p084-i131-m10','wilson02-p210-m018','sa-mountford-caves-p126-m021','valc-doscui-p029-m04','iberia-cabre15-p170-m04','minateda-breuil1920-p042-m15','solana-covachas-p097-m17','ar-comechingones-p281-m25','iberia-cabre15-p164-m01','brandberg-ap20-naib151-p270-12','kalbak-tash-kubarev-w4-p271-05','gabarnmang-p306-p306-m011','pasiega-breuil1913-i285-m07'}
WIDTH=[1,.9986,.9954,.99,.9822,.973,.96,.9427,.9216,.8962,.8679,.835,.7986,.7597,.7186,.6732,.6213,.5722,.5322]   # Robinson 1974, at every fifth degree
FOOT,HEAD,WEST=7.5,12.6,2.5   # so much more room at the foot, at the top and at the left, in mm
def P(lon,lat): return W/2+(np.asarray(lon,float)-30)*.93*np.interp(np.abs(lat),np.arange(0,91,5),WIDTH),4+(sy(lat)-sy(LAT[0]))/(sy(LAT[1])-sy(LAT[0]))*(H-8)
def land(ax,color):
    """the coasts of Natural Earth, 1 to 110 million, up to the north of Greenland"""
    T=json.load(open('atlas/package/land-110m.json'));k,o=T['transform']['scale'],T['transform']['translate'];A=[np.cumsum(np.array(a,float),0)*k+o for a in T['arcs']];ring=lambda r:np.vstack([A[a] if a>=0 else A[~a][::-1] for a in r])
    def pol(g): return [p for q in g['geometries'] for p in pol(q)] if g['type']=='GeometryCollection' else ([g['arcs']] if g['type']=='Polygon' else list(g['arcs']))
    V,K=[],[]
    for r in (r for p in pol(T['objects']['land']) for r in p):
        q=ring(r)
        if q[:,1].max()<-58: continue
        L=np.where(q[:,0]<-150,q[:,0]+360,q[:,0]) if np.ptp(q[:,0])>300 else q[:,0];x,y=P(L,q[:,1]);V+=list(zip(x,y));K+=[MP.MOVETO]+[MP.LINETO]*(len(x)-2)+[MP.CLOSEPOLY]
    ax.add_patch(PathPatch(MP(V,K),facecolor=color,edgecolor='none',zorder=1))
d=everything();d=d[d.ok&d.clear&(d.k==7)&d.row&d.lat.notna()];d=d[~d.id.isin(AVOID)&(d.solid|(d.technique=='painting'))].sample(frac=1,random_state=4);d=d[~d.id.isin(CUT)];d=d[d.groupby('country').cumcount()<MOST].reset_index(drop=True);also_atlas();x,y=P(d.lon,d.lat)
if SHEET:
    for n in range(0,len(d),135):
        fig=page(300,190);ax=canvas(fig)
        for j,i in enumerate(d.id[n:n+135]):
            q=np.vstack(outline(i));c,r=j%15,j//15;soft(ax,i,10+c*20,180-r*21,14/np.ptp(q,0).max());ax.text(10+c*20,170.5-r*21,i[-24:],fontsize=3.6,ha='center')
        fig.savefig(f'g12/look/earth_sheet_{n//135}.png',dpi=130);plt.close(fig)
    print(len(d));sys.exit()
B=np.array([np.ptp(np.vstack(outline(i)),0) for i in d.id]);s=np.minimum(5.9/np.sqrt(B[:,0]*B[:,1]),9.4);w,h=B[:,0]*s,B[:,1]*s;p=settle(x,y,w,h);print(len(d),'drawn,',d.country.nunique(),'countries',d.country.value_counts().to_dict())
# the person from Zalavruga in Karelia comes out in the sea north of the coast: to the nearest free place on land
j=d.index[d.id=='whitesea-rav1938-pl12-003'][0];o=np.arange(len(d))!=j;best=None
for X in np.arange(W/2+GUT+w[j]/2,W/2+60,.2):
    for Y in np.arange(120,P(0,71.5)[1]-h[j]/2,.2):
        g=np.maximum(abs(p[o,0]-X)-(w[o]+w[j])/2,abs(p[o,1]-Y)-(h[o]+h[j])/2).min();e=np.hypot(X-x[j],Y-y[j])
        if g>.4 and (best is None or e<best[0]): best=(e,X,Y,g)
print('Zalavruga: %.1f mm from its place, %.1f, %.1f, %.1f mm from its neighbour'%best);p[j]=best[1:3]
d['x'],d['y'],d['s']=p[:,0],p[:,1],s;d[['id','k','mclass','country','lat','lon','x','y','s']].to_csv('v12/travel/earth.csv',index=False);far=np.hypot(d.x-x,d.y-y);print('farthest from its place',far.max().round(1),'mm:',d.id[far.argmax()])
for side,name in ((0,'left'),(1,'right')):
    more=0 if side else WEST;fig=page(150+more,H+FOOT+HEAD);ax=canvas(fig);ax.set_xlim(150*side-more,150+150*side);ax.set_ylim(-FOOT,H+HEAD);land(ax,'#cfcfcf');n=0
    for r in d.itertuples():
        if (r.x>W/2)==side: soft(ax,r.id,r.x,r.y,r.s);n+=1
    fig.savefig(f'v12/travel/earth_{name}_full.pdf');print(n,'on the',name,'of',len(d));subprocess.run([sys.executable,'g12/thin.py',f'v12/travel/earth_{name}_full.pdf',f'g12/new/earth_{name}.pdf'],check=True)
