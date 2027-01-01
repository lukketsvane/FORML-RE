"""What the database holds: 42 of its kinds by the names of the catalogue, one chosen figure for each, and how many there are. One full page."""
import sys,json;sys.path.insert(0,'work')
from kinds_cand import *
import cv2
from draw import Path
C={int(k):v for a in (0,14,28) for k,v in json.load(open(f'tmp/kinds{a}.json')).items()}
PICK={0:10,1:0,2:0,3:7,4:8,5:0,6:8,7:3,8:1,9:9,10:10,11:12,12:12,13:0,14:4,15:7,16:3,17:0,18:3,19:10,20:12,21:11,22:8,23:13,24:6,25:8,26:7,27:2,28:10,29:3,30:2,31:7,32:5,33:4,34:10,35:5,37:11,38:3,39:3,40:9,41:4}
MORE=json.load(open('tmp/kinds_more.json')) if os.path.exists('tmp/kinds_more.json') else {}
d=everything();d=d[d.ok&~d.id.isin(AVOID)];also_atlas();n=d.catalogue.value_counts()
Z=[(t,int(sum(n.get(x,0) for x in k)),MORE.get(t) or C[j][PICK[j]]) for j,(t,k) in enumerate(K) if j!=36]
if 'tridents' in MORE: Z.append(('tridents',int(n['trident']),MORE['tridents']))
Z=sorted(Z,key=lambda z:-z[1]);W,H=141.,178.;nc,nr=6,7;cw,ch=W/nc,H/nr;fig=page(W,H);ax=canvas(fig);print(len(Z),[(t,m) for t,m,_ in Z])
def thin(f,x,y,s):
    soft(ax,f,0,0,s);p=ax.patches[-1];q=p.get_path();p.remove();V=[]
    for r in q.to_polygons(closed_only=False):
        z=cv2.approxPolyDP(np.round(r*2000).astype(np.int32)[:,None],12,True)[:,0]/2000
        if len(z)>2: V.append(z+[x,y])
    ax.add_patch(PathPatch(Path.make_compound_path(*[Path(np.vstack([v,v[:1]]),closed=True) for v in V]),facecolor=INK,edgecolor='none',lw=0))
for j,(t,m,f) in enumerate(Z):
    c,r=j%nc,j//nc;x=(c+.5)*cw;y=H-r*ch;X=np.vstack(outline(f));w,h=np.ptp(X,0);s=min(18.6/w,15.2/h);s*=min(1,(.62/(w*h))**.25) if w*h>.62 else 1
    thin(f,x,y-8.6,s);ax.text(x,y-17.7,t,fontsize=9.2,ha='center',va='top');ax.text(x,y-21.2,f'{m:,}'.replace(',','\u2009'),fontsize=9.2,ha='center',va='top',style='italic')
fig.savefig('work/figs/kinds.pdf');fig.savefig('work/figs/kinds.png',dpi=170)
