"""Seven places, and one slice of the ring for each. In the middle the runner of page 3 with five limbs and a dot on each of the seven stretches; round it all 508 clear painted figures with six limbs in seven equal slices of 73 seats: grey, a row; black, three forks. The seats were packed by v11/free/free_wheel.py."""
import sys;sys.path[:0]=['v11/free','work','v11'];ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import os,pickle
from scipy.spatial import cKDTree
from seven import *                                    # the runner without its sixth limb (less), and the seven stretches (A7)
sys.path.insert(0,'v11/free');sys.modules.pop('lib',None);from lib import melt,frame,solid;from pack import sample
GREY='#838383';W=141.;Q=pd.read_pickle('v11/Q.pkl');C=Q[(Q.k==6)&Q.technique.eq('painting')];B=C[C.pairs==3].sort_index();A=C[C.pairs==2].sample(frac=1,random_state=4);assert (len(C),len(B),len(A))==(508,76,432)
b=B.sort_values('i').id.tolist();st=[40,45,64];rest=[f for n,f in enumerate(b) if n not in st];rest=[rest[i] for i in np.random.default_rng(8).permutation(len(rest))];ids=rest+[b[n] for n in st]+list(A.id)
fig=page(W,W);ax=canvas(fig);O=np.array([W/2,W/2-.1])
def dp2(p,tol): return cv2.approxPolyDP((p*8192).astype(np.int32)[:,None],tol*8192,True)[:,0]/8192.
def shape(f): o=[q for q in (dp2(p,.003) for p in melt(f,N=700,least=.003)) if len(q)>=3 and abs(area(q))>.0006];c,b=frame(o);k=min(4.72/np.sqrt(b[0]*b[1]),5.9/b.max());return [(p-c)*k for p in o]
SH=[shape(f) for f in ids];pos=pickle.load(open('v11/free/tmp/free_wheel.pkl','rb'))
for turn in range(12):
    T=[cKDTree(sample(P,260)+p) for P,p in zip(SH,pos)];nr=[(a,b,T[a].query(T[b].data)[0].min()) for a,b in cKDTree(pos).query_pairs(8.5)];bad={x for a,b,d in nr if d<.24 for x in (a,b)}
    if not bad: break
    for x in bad: SH[x]=[q*.96 for q in SH[x]]
SCRAPS={'minateda-breuil1920-p059-m04','pasiega-breuil1913-i244-m04'}                   # strips cut from a printed page: counted, and not drawn
for P,p,n in zip(SH,pos,range(508)):
    if ids[n] not in SCRAPS: ax.add_patch(PathPatch(solid([q+p+O for q in P]),facecolor=INK if n<76 else GREY,edgecolor='none',zorder=3))
R=vec(less);X=np.vstack(R)
from scipy.optimize import minimize
c=minimize(lambda c:np.hypot(*(X-c).T).max(),X.mean(0),method='Nelder-Mead').x;rr=np.hypot(*(X-c).T).max();sz=float(ARG[0]) if ARG else 23.6;sz=sz/rr;f=lambda p:(np.asarray(p)-c)*sz+O;print('runner',round(sz,1),'mm to the unit; radius',round(rr*sz,1))
ax.add_patch(PathPatch(compound([f(p) for p in R]),facecolor=INK,edgecolor='none',zorder=4))
for n,p in enumerate(A7): ax.plot(*f(mid(p)),'o',ms=5.2,mfc=INK if n+1==2 else '#bdbdbd',mec='white',mew=1.1,zorder=6)
r=np.hypot(*np.vstack([sample(P,60)+p for P,p in zip(SH,pos)]).T);print('ring from',r.min().round(1),'to',r.max().round(1))
fig.savefig('v11/figs/wheel.pdf');fig.savefig('v11/figs/wheel.png',dpi=170);print(os.path.getsize('v11/figs/wheel.pdf')//1000,'kB')
