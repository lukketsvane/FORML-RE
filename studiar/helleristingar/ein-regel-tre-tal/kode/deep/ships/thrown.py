"""Ships with ten to fourteen strokes, hull pulled straight, posts left out. Left as they stand on the rock, right the same strokes thrown along the same hull, the first and the last kept."""
import sys;sys.path.insert(0,'deep/ships')
from lay import *
I=pd.read_pickle('deep/ships/order.pkl');t=pd.read_pickle('deep/ships/t0.pkl').set_index('id');BAD={718,731,737,741,752,755,739,725,728,744}
def ok(f):
    r=T[f];K=r['K']
    if not 10<=r['n']<=14 or len(K)!=r['n']: return False
    g=np.median(np.diff(r['c']));w=[np.ptp(k[:,0]) for k in K];e=[abs(np.abs(k[k[:,1]<1e-6,0]).max()) for k in K];h=[np.ptp(k[:,1]) for k in K]
    return max(w)<1.05*g and max(e)<.6*g and max(abs(k[:,0]).max() for k in K)<1.05*g and np.std(h)/np.mean(h)<.35 and min(h)>.35*max(h)
X=[];seen=[]
for j,f in enumerate(I):
    if not ok(f) or j in BAD: continue
    s=np.array(T[f]['c']);q=(s-s[0])/(s[-1]-s[0])
    if any(min(abs(q-z).max() if len(q)==len(z) else 1,abs(1-q[::-1]-z).max() if len(q)==len(z) else 1)<.013 for z in seen): print('twice',j);continue
    seen.append(q);X.append((max(k[:,1].max() for k in T[f]['K'])/(s[-1]-s[0]),j))
print(len(X),[j for _,j in X]);rng=np.random.default_rng(4);X=[(h,j) for h,j in X if .06<h<.17];pick=sorted(rng.choice(len(X),min(20,len(X)),replace=False));X=[X[i] for i in pick];W=66.;rh=[h*(W-5)+3.1 for h,_ in X];H=sum(rh)+1;print(len(X),H);k=min(1,178/H)
fig=page(141,H*k);ax=canvas(fig);y=H*k
for (h,j),q in zip(X,rh):
    r=T[I[j]];s=np.array(r['c']);y-=q*k;m=(W-5)/(s[-1]-s[0]);p=(s-s[0])*m;thrown=np.r_[0,np.sort(rng.random(len(p)-2))*p[-1],p[-1]]
    for x0,pos in ((2.5,p),(141-W+2.5,thrown)):
        ax.plot([x0-2.5,x0+W-2.5],[y+.6]*2,color=INK,lw=1.3,solid_capstyle='butt')
        for c,K in zip(pos,r['K']):
            g=np.c_[[g1(K[:,i],3,mode='wrap') for i in (0,1)]].T if len(K)>20 else K;ax.add_patch(PathPatch(compound([g*m+[x0+c,y+.4]]),facecolor=INK,edgecolor=INK,lw=.1))
fig.savefig('deep/ships/figs/thrown.pdf');fig.savefig('deep/ships/figs/thrown.png',dpi=150)
