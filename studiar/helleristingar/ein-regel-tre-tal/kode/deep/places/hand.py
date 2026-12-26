"""How far does a hand reach? For a ship: is a ship from its own drawing, its own rock, the next rock, the next parish more like it than a ship from far away (over 50 km)?"""
import sys;sys.path[:0]=['work','deep/places']
from deep import *
from scipy.stats import rankdata,norm
from scipy.cluster.hierarchy import fcluster,linkage
from scipy.spatial.distance import squareform
from twins import bits,overlap
def ns(x): x=np.asarray(x,float);return norm.ppf((rankdata(x)-.5)/len(x))
def km(la,lo):
    a=np.radians(la);b=np.radians(lo);return 6371*2*np.arcsin(np.sqrt(np.clip(np.sin((a[:,None]-a)/2)**2+np.cos(a)[:,None]*np.cos(a)*np.sin((b[:,None]-b)/2)**2,0,1)))
def nordic(h,kind='bronze_age_ship',lo=3):
    d=everything();q=d[d.ok&(d.half2==h)&d.source.str.contains('archive|shfa')&d.country.isin(['SE','NO','DK','FI'])&d.lat.notna()&(d.mclass==kind)&d.k.between(lo,30)&(d['len']>0)&(d.maxr>0)].reset_index(drop=True)
    q['drawing']=q.id.str.replace(r'(_\d+|-c\d+)$','',regex=True);q['p']=q.groupby(['lat','lon']).ngroup();u=q.groupby('p')[['lat','lon']].first();D=km(u.lat.to_numpy(),u.lon.to_numpy());c=fcluster(linkage(squareform(D,checks=False),'single'),.05,'distance');q['R']=c[q.p]-1
    g=q.groupby('R')[['lat','lon']].mean();return q,km(g.lat.to_numpy(),g.lon.to_numpy())
def looks(q):
    """what a figure looks like, in numbers: limbs, height, thickness, line, closed fields, how full; and of its limbs their mean length, spread, and how many point up"""
    L=limbs();L=L[L.id.isin(set(q.id))];g=L.groupby('id');a=pd.DataFrame({'mean':g.p.mean(),'sd':g.p.std().fillna(0)/g.p.mean(),'lb':np.log((g.b.mean()).clip(1e-3))});L['up']=np.sin(L.dir)<-.7;L['down']=np.sin(L.dir)>.7;a['up']=L.groupby('id').up.mean();a['down']=L.groupby('id').down.mean();a=a.reindex(q.id)
    f={'limbs':q.k,'height':q.h/q.w,'breadth':q.maxr,'line':q['len'],'fields':q.holes.clip(0,3),'fill':q.ink/q.hull.clip(1)}
    f.update({c:a[c].fillna(a[c].median()).to_numpy() for c in a});return pd.DataFrame({c:ns(v) for c,v in f.items()})
def groups(q,D,no_twin=False):
    R=q.R.to_numpy();d=D[R][:,R];dr=q.drawing.to_numpy();sd=dr[:,None]==dr;sr=R[:,None]==R;np.fill_diagonal(sd,False);np.fill_diagonal(sr,False)
    return {'same drawing':sd,'same rock, other drawing':sr&~(dr[:,None]==dr),'.05 to .3 km':~sr&(d<.3)&(R[:,None]!=R),'.3 to 1 km':~sr&(d>=.3)&(d<1),'1 to 3 km':(d>=1)&(d<3)&~sr,'3 to 10 km':(d>=3)&(d<10),'10 to 50 km':(d>=10)&(d<50),'over 50 km':d>=50,'over 3 km':d>=3}
def run(q,D,Z,rng,B=300,base='over 3 km',tw=None):
    X=Z.to_numpy();X=X/X.std(0);E=np.sqrt(((X[:,None]-X[None])**2).sum(-1));G=groups(q,D);G={n:M&~tw for n,M in G.items()} if tw is not None else G;R=q.R.to_numpy();o={}
    srt=[np.sort(E[i][G[base][i]]) for i in range(len(q))]
    for n,M in G.items():
        if n==base: continue
        s=np.full(len(q),np.nan)
        for i in range(len(q)):
            j=np.flatnonzero(M[i])
            if len(j) and len(srt[i]): s[i]=1-np.searchsorted(srt[i],E[i][j]).mean()/len(srt[i])
        t=pd.DataFrame({'s':s,'R':R}).dropna();a=t.groupby('R').s.agg(['sum','size']);a['w']=np.minimum(a['size'],6)/a['size'];S=(a['sum']*a.w).to_numpy();N=(a['size']*a.w).to_numpy()
        b=[S[k].sum()/N[k].sum() for k in rng.integers(len(S),size=(B,len(S)))];o[n]=(S.sum()/N.sum(),*np.percentile(b,[2.5,97.5]),len(t),len(a))
    return o,E,G
if __name__=='__main__':
    for kind in ('bronze_age_ship','anthropomorph','quadruped_other'):
        q,D=nordic(0,kind);Z=looks(q);also_atlas();V=overlap(np.array([bits(i) for i in q.id]));tw=V>.6;np.fill_diagonal(tw,False);same=q.R.to_numpy()[:,None]==q.R.to_numpy();print('pairs of tracings alike as twins, on one rock',(tw&same).sum()//2,'on two',(tw&~same).sum()//2);rng=np.random.default_rng(1);o,E,G=run(q,D,Z,rng,tw=tw);print(kind,len(q),'figures',q.R.nunique(),'rocks')
        for n,v in o.items(): print(f'   {n:26s} {100*v[0]:.1f} [{100*v[1]:.1f} {100*v[2]:.1f}]  figures {v[3]} rocks {v[4]}')
        X=np.c_[pd.get_dummies(q.source).to_numpy(float),Z.limbs];Z2=pd.DataFrame({c:Z[c]-X@np.linalg.lstsq(X,Z[c],rcond=None)[0] for c in Z if c!='limbs'});o,_,_=run(q,D,Z2,rng,tw=tw);print('  without number of limbs and archive:',' '.join(f'{100*v[0]:.1f}[{100*v[1]:.1f} {100*v[2]:.1f}]' for v in o.values()))
