"""Each line one rock in Tanum, from north to south: every rock with at least seven ships that bear looking at, seven ships from each by lot. Twice: rocks-a.pdf in the ink of the tracings, rocks-b.pdf the same ships as middle lines with one pen. All laid level."""
import sys;sys.path[:0]=['work','deep/places']
from hand import *
from plates import once
from ink import ink
also_atlas();q,D=nordic(0);BAD=set(x.split()[0] for x in open('deep/places/drop_rocks.txt')) if os.path.exists('deep/places/drop_rocks.txt') else set()
q=q[q.lat.between(58.64,58.77)&q.lon.between(11.2,11.45)&~q.id.isin(BAD|AVOID)];L=[]
for (r,s),g in q.groupby(['R','source']):
    if len(g)<7: continue
    g=g.sample(len(g),random_state=4);g=g[once(g.id.tolist())]
    if len(g)>=7: L.append((len(g),r,g.lat.mean(),g.lon.mean(),g.site.iloc[0],g.head(7)))
best={}
for t in sorted(L,key=lambda t:t[0]): best[t[1]]=t
from axis import tree_of
def level(E):
    X=np.vstack(E);X=X-X.mean(0);w,v=np.linalg.eigh(X.T@X);a=v[:,1];a=a if a[0]>0 else -a;return np.array([[a[0],a[1]],[-a[1],a[0]]])
def put(E,R): E=[e@R.T for e in E];X=np.vstack(E);c=(X.min(0)+X.max(0))/2;return [e-c for e in E],np.ptp(X,0)
from ink import smooth
L=sorted(best.values(),key=lambda t:-t[2]);n=len(L);RH=178/n;W=126;PG={p:page(141,178) for p in 'ab'};AX={p:canvas(PG[p]) for p in 'ab'}
for i,(m,r,la,lo,site,g) in enumerate(L):
    y=178-RH*(i+.5);B=[]
    for f in g.sort_values('k').id: T=[e[2] for e in tree_of(f)[0]];R=level(T);B.append((f,put(T,R),put(smooth(f),R)))
    for p,j in (('a',2),('b',1)):
        ax=AX[p];S=[b[j][1] for b in B];sz=[min(16.8/s[0],(RH-2.4)/s[1]) for s in S];gap=(W-sum(z*s[0] for z,s in zip(sz,S)))/6;x=.4
        for b,z,s in zip(B,sz,S):
            if p=='b':
                for e in b[1][0]: ax.plot(e[:,0]*z+x+s[0]*z/2,e[:,1]*z+y,color=INK,lw=1.2,solid_capstyle='round',solid_joinstyle='round')
            else: ax.add_patch(PathPatch(compound([q*z+[x+s[0]*z/2,y] for q in b[2][0] if len(q)>2]),facecolor=INK,edgecolor='none'))
            x+=s[0]*z+gap
        if i<n-1:
            k=km(np.array([la,L[i+1][2]]),np.array([lo,L[i+1][3]]))[0,1];ax.plot([0,W],[y-RH/2]*2,color=HAIR,lw=.4);ax.text(141,y-RH/2,(f'{k:.1f}'.lstrip('0'))+' km',fontsize=9,va='center',ha='right')
    print(i+1,site,[b[0] for b in B])
for p in 'ab': PG[p].savefig(f'deep/places/figs/rocks-{p}.pdf');PG[p].savefig(f'deep/places/figs/rocks-{p}.png',dpi=150)
