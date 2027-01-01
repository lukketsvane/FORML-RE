"""How far does a likeness carry? 0: no more alike than two strangers from anywhere. 1: one figure with itself.
Figures are always set against their own kind. A sheet is one picture of a rock in an archive, or one page or plate of a book, whichever the database
has. Sheets are compared by the kilometres between their points on the map. Many sheets share one point, and then they are of the same place.
Every sheet counts as at most 12 figures of a kind, and the limits come from drawing whole districts (one degree by one degree) anew."""
import sys;sys.path[:0]=['work','deep/reach']
from deep import *
import cv2;cv2.setNumThreads(1)
from scipy.stats import norm
from joblib import Parallel,delayed
EDGES=np.array([1,100,400,1000,21000.]);STEPS=['one sheet','same place','to 100 km','100 to 400','400 to 1,000','farther'];CAP=12
LAND={'SE':'Europe','NO':'Europe','DK':'Europe','FI':'Europe'}
NOLIMB=['cup_mark','cross','circle','ring','geometric_spiral','spiral','labyrinth','footprint','handprint','concentric_circle','wheel_cross','sun_wheel']
z=lambda x:norm.ppf((pd.Series(np.asarray(x,float)).rank().to_numpy()-.5)/len(x))
def km(a,b,la,lo):
    a,b,la,lo=map(np.radians,(a,b,la,lo));h=np.sin((la-a)/2)**2+np.cos(a)*np.cos(la)*np.sin((lo-b)/2)**2;return 12742*np.arcsin(np.sqrt(np.clip(h,0,1)))
def table(half,lo=5,hi=14):
    """figures with a place on the map, of kinds with 60 or more in this half. the sheet takes the place of the rock"""
    d=everything();d=d[d.ok&d.k.between(lo,hi)&d.lat.notna()&d.lon.notna()&~d.mclass.isin(NOLIMB)];d=d if half is None else d[d.half2==half];d=d[d.groupby('mclass').id.transform('size')>=60].reset_index(drop=True);d['name']=d.rock.astype(str)
    p=d.id.str.extract(r'^(?:hr|fg)_([0-9a-f]{12})_')[0];p=p.fillna(d.id.str.extract(r'^(shfa-\d+)-')[0]);d['rock']=d.name.where(p.isna(),d.name+'#'+p.fillna(''));e=d.groupby('country').continent.agg(lambda x:x.dropna().mode().iloc[0] if x.notna().any() else None).to_dict();d['continent']=d.continent.fillna(d.country.map({**e,**LAND}));return d
def twice(d,X,a=None,A=None,near=.97):
    """which figures are the same drawing as an earlier one of their kind, within a kilometre: put into the database twice, or traced twice. a, A: earlier figures from the other half"""
    z=np.zeros(len(d),bool);la,lo=d.lat.to_numpy(),d.lon.to_numpy()
    for m,i in d.groupby('mclass').indices.items():
        for u in range(0,len(i),1500):
            j=i[u:u+1500];q,w=np.nonzero(X[j]@X[i].T>near);q,w=j[q],i[w];k=(w<q)&(km(la[q],lo[q],la[w],lo[w])<1);z[q[k]]=True
            if a is not None:
                h=np.flatnonzero((a.mclass==m).to_numpy())
                if len(h): q,w=np.nonzero(X[j]@A[h].T>near);q,w=j[q],h[w];k=km(la[q],lo[q],a.lat.to_numpy()[w],a.lon.to_numpy()[w])<1;z[q[k]]=True
    return z
class Pairs:
    """sums over all pairs of rocks, kept by district, so that districts can be drawn anew"""
    def __init__(s,d,V,cells,raw=False,edges=EDGES):
        V=np.asarray(V,float);V=V[:,None] if V.ndim==1 else V;V=V if raw else V/np.sqrt((V**2).sum(1).mean());key=d[cells].astype(str).agg('|'.join,axis=1).to_numpy();g=pd.factorize(pd.Series(key)+'#'+d.rock.astype(str).to_numpy())[0];n=np.bincount(g);f=np.zeros(len(n),int);f[g]=np.arange(len(g));B=len(edges)+1
        M=np.zeros((len(n),V.shape[1]));np.add.at(M,g,V);q=np.bincount(g,(V**2).sum(1));lat=np.bincount(g,d.lat)/n;lon=np.bincount(g,d.lon)/n;b=pd.factorize(np.floor(lat).astype(int).astype(str).astype(object)+'/'+np.floor(lon).astype(int).astype(str).astype(object))[0];K=b.max()+1;w=np.minimum(n,CAP).astype(float);N=np.zeros((K*K,B));D=np.zeros((K*K,B))
        j=n>1;own=np.zeros(len(n));own[j]=((M[j]**2).sum(1)-q[j])/(n[j]*(n[j]-1.));M/=n[:,None];ww=np.where(j,w*(w-1)/2,0);np.add.at(N[:,0],b*K+b,own*ww);np.add.at(D[:,0],b*K+b,ww)
        for i in pd.Series(np.arange(len(n))).groupby(key[f]).indices.values():
            if len(i)<2: continue
            a,h=np.triu_indices(len(i),1);a,h=i[a],i[h];t=np.digitize(km(lat[a],lon[a],lat[h],lon[h]),edges[:-1])+1;x=w[a]*w[h];y=x*np.einsum('ij,ij->i',M[a],M[h]);c=(np.minimum(b[a],b[h])*K+np.maximum(b[a],b[h]))*B+t;N+=np.bincount(c,y,K*K*B).reshape(-1,B);D+=np.bincount(c,x,K*K*B).reshape(-1,B)
        u=np.flatnonzero(D.sum(1)>0);s.K=K;s.N=N[u];s.D=D[u];s.a,s.h=u//K,u%K
    def at(s,m=None):
        y=np.ones(len(s.a)) if m is None else np.where(s.a==s.h,m[s.a],m[s.a]*m[s.h]).astype(float);d=y@s.D;return np.where(d>0,(y@s.N)/np.maximum(d,1e-9),np.nan)
    def limits(s,B=400,seed=0):
        r=np.random.default_rng(seed);return np.nanpercentile([s.at(np.bincount(r.integers(s.K,size=s.K),minlength=s.K)) for _ in range(B)],[2.5,97.5],0)
class Alike(Pairs):
    """the share of pairs that are alike. same(i): for the figures i of one cell a square of 0 and 1, or of shares"""
    def __init__(s,d,same,cells,edges=EDGES):
        lat,lon=d.lat.to_numpy(),d.lon.to_numpy();dis=pd.factorize(np.floor(lat).astype(int).astype(str).astype(object)+'/'+np.floor(lon).astype(int).astype(str).astype(object))[0];s.K=K=dis.max()+1;B=len(edges)+1;N=np.zeros((K*K,B));D=np.zeros((K*K,B))
        for i in d.groupby(cells).indices.values():
            r=pd.factorize(d.rock.to_numpy()[i])[0];o=np.argsort(r,kind='stable');i=i[o];r=r[o];st=np.flatnonzero(np.r_[True,r[1:]!=r[:-1]]);n=np.diff(np.r_[st,len(i)]).astype(float);w=np.minimum(n,CAP);S=np.asarray(same(i),np.float32);C=np.add.reduceat(np.add.reduceat(S,st,0),st,1).astype(float);b=dis[i[st]];la,lo=lat[i[st]],lon[i[st]]
            j=n>1;own=(np.diag(C)[j]-np.add.reduceat(np.diag(S),st)[j])/(n[j]*(n[j]-1));ww=w[j]*(w[j]-1)/2;np.add.at(N[:,0],b[j]*K+b[j],own*ww);np.add.at(D[:,0],b[j]*K+b[j],ww)
            a,h=np.triu_indices(len(st),1)
            if len(a)==0: continue
            t=np.digitize(km(la[a],lo[a],la[h],lo[h]),edges[:-1])+1;x=w[a]*w[h];y=x*C[a,h]/(n[a]*n[h]);c=(np.minimum(b[a],b[h])*K+np.maximum(b[a],b[h]))*B+t;N+=np.bincount(c,y,K*K*B).reshape(-1,B);D+=np.bincount(c,x,K*K*B).reshape(-1,B)
        u=np.flatnonzero(D.sum(1)>0);s.N=N[u];s.D=D[u];s.a,s.h=u//K,u%K
def nearest(d,X,by='mclass',top=.2,far=1000,seed=0,M=400000):
    """for every kind, how near two figures must be to be among the nearest fifth of strangers, that is of pairs more than a thousand kilometres apart (or of all on two sheets, where a kind has too few such)"""
    r=np.random.default_rng(seed);la,lo=d.lat.to_numpy(),d.lon.to_numpy();R=pd.factorize(d.rock)[0];T={}
    for m,i in d.groupby(by).indices.items():
        n=np.bincount(R[i],minlength=R.max()+1)[R[i]];p=np.minimum(n,CAP)/n;p=p/p.sum();a,b=r.choice(i,M,p=p),r.choice(i,M,p=p);q=R[a]!=R[b];f=q&(km(la[a],lo[a],la[b],lo[b])>far);f=f if f.sum()>5000 else q;T[m]=np.quantile(np.einsum('ij,ij->i',X[a[f]],X[b[f]]),1-top)
    return T
def say(name,p):
    e=p.at();b=p.limits();print(f'{name:34s}',' '.join(f'{x:6.3f}({l:5.2f},{h:5.2f})' for x,l,h in zip(e,*b)),flush=True);return e
def look(d,N=40):
    """every figure drawn at one size in a frame of 20 by 20 squares, turned so that its heavier half is to the left; and which half that was"""
    also_atlas();P=paths()
    def f(s):
        try:
            Q=[c for x in s[1:] for c in polys(x)];q=np.vstack(Q);lo=q.min(0);hi=q.max(0);k=(N-6)/(hi-lo).max();o=(N-(hi-lo)*k)/2;im=np.zeros((N,N),np.uint8);cv2.fillPoly(im,[np.round(((c-lo)*k+o)*16).astype(np.int32) for c in Q],1,cv2.LINE_8,4);im=im.astype(np.float32);x=(im.sum(0)@(np.arange(N)-N/2+.5))/im.sum()/((hi-lo)[0]*k)
            return x,cv2.GaussianBlur(im[:,::-1] if x>0 else im,(0,0),1.6)[::2,::2].ravel()
        except Exception: return np.nan,np.zeros(N*N//4,np.float32)
    Z=Parallel(4,batch_size=200)(delayed(f)(P[i]) for i in d.id);X=np.array([a[1] for a in Z]);X/=np.linalg.norm(X,axis=1,keepdims=True).clip(1e-9);return np.array([a[0] for a in Z]),X
inkind=lambda d,X,by='mclass':X-pd.DataFrame(X).groupby([d[c] for c in ([by] if isinstance(by,str) else by)]).transform('mean').to_numpy()
