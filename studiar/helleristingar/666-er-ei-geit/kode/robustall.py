"""the number of a figure counted in 28 ways at once, with warnings a careful person would give: python robustall.py PART PARTS
   out: {row: (Counter of drawings over the 28 ways, warnings)} for every figure that gets a number in at least one way"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode',S+'work']
import collections,pickle,time
from read3 import *
from skel import clean,graph,G
SK=[(8.,.5,1.5),(6.,.35,1.5),(11.,.8,1.5),(8.,.5,1.0)]               # shortest limb in pixels, share of the blob it has to stick out, how near two joints are one
def direction(p,w,soft):
    q,L=even(p.astype(float))
    if L<max(2.2*w,8): return None
    sg=max(1.5,.6*w,.03*L) if soft else max(1.5,.6*w);k=int(3*sg)+1;g=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);g/=g.sum()
    z=np.pad(q,((k,k),(0,0)),mode='reflect',reflect_type='odd');z=np.c_[np.convolve(z[:,0],g,'valid'),np.convolve(z[:,1],g,'valid')]
    d=np.diff(z,axis=0);return np.unwrap(np.arctan2(d[:,1],d[:,0])),z
def runs(a,X):
    x=np.radians(X);out=[];lo=hi=0;run=0
    for i in range(1,len(a)):
        if a[i]<a[lo]: lo=i
        if a[i]>a[hi]: hi=i
        if run==0:
            if a[i]-a[lo]>=x: run=1;hi=i;out.append([lo,i])
            elif a[hi]-a[i]>=x: run=-1;lo=i;out.append([hi,i])
        elif run==1:
            if a[hi]-a[i]>=x: out[-1][1]=hi;run=-1;out.append([hi,i]);lo=i
        elif a[i]-a[lo]>=x: out[-1][1]=lo;run=1;out.append([lo,i]);hi=i
    if out: out[-1][1]=hi if run==1 else lo
    return out
def corners(a,s,e,w,L):
    """two corners the same way with a straight piece between them are two for the eye"""
    T=abs(a[e]-a[s]);need=max(2.5*w,.18*L)
    if T<np.radians(100): return [(s,e)]
    b=np.abs(a[s:e+1]-a[s]);n=len(b);j=0;best=None
    for i in range(n):
        j=max(j,i)
        while j+1<n and b[j+1]-b[i]<np.radians(14): j+=1
        if j-i>=need and b[i]>=np.radians(45) and T-b[j]>=np.radians(45) and (best is None or j-i>best[1]-best[0]): best=(i,j)
    if best is None: return [(s,e)]
    m=s+(best[0]+best[1])//2;return corners(a,s,m,w,L)+corners(a,m,e,w,L)
def tree(g,cl,dt,ways):
    """for one skeleton: the lines, then the drawing in each way of finding bends"""
    N=g.N;V=[u for u in g.inc if g.inc[u]];Ls=[];warn=set()
    if not g.E: return None
    H,W=dt.shape
    for e in g.E.values():
        if e[0]==e[1]: return None
        u,v,L,r,p=e;p=np.asarray(p,float)
        if np.hypot(*(p[0]-N[u,:2]))>np.hypot(*(p[-1]-N[u,:2])): p=p[::-1]
        q,tot=even(np.vstack([N[u,:2],p,N[v,:2]]));ds=np.linspace(0,tot,len(q));lo=N[u,2]*.8 if g.deg(u)>2 else 0;hi=tot-(N[v,2]*.8 if g.deg(v)>2 else 0);k=(ds>=lo)&(ds<=hi);q2=q[k] if k.sum()>=4 else q
        rr=dt[np.clip(q2[:,1].round().astype(int),0,H-1),np.clip(q2[:,0].round().astype(int),0,W-1)];q3=trim(q2,rr,g.deg(u)==1,g.deg(v)==1);w=2*float(np.median(rr))
        Ls.append((u,v,q3,w));lf=[x for x in (u,v) if g.deg(x)==1]
        if len(g.E)>1 and len(lf)==1:
            b=v if lf[0]==u else u
            if tot+N[lf[0],2]-N[b,2]<1.35*w: warn.add('stub')
    out=[]
    for X,soft,split in ways:
        A={u:[] for u in V};c=10**6
        for u,v,q3,w in Ls:
            z=direction(q3,w,soft);n=0
            if z is not None:
                a,zz=z;R=runs(a,X)
                if split: R=[t for s,e in R for t in corners(a,s,e,w,len(a))]
                n=len(R)
                if X==60. and soft and not split:
                    rr=dt[np.clip(zz[:,1].round().astype(int),0,H-1),np.clip(zz[:,0].round().astype(int),0,W-1)]
                    for s,e in R:
                        h=(a[s]+a[e])/2;j=s+int(np.argmin(np.abs(a[s:e+1]-h)))
                        if rr[min(j,len(rr)-1)]>1.7*np.median(rr) or rr[min(j,len(rr)-1)]>.9*w and min(j,len(rr)-j)<.8*w and False: warn.add('in body')
            t=u
            for _ in range(n): c+=1;A[t].append(c);A[c]=[t];t=c
            A[t].append(v);A[v].append(t)
        if len(A)-1!=sum(map(len,A.values()))//2: return None
        out.append(free(A) if len(A)<=26 else 'big')
    return out,warn
WAYS=[(45.,1,0),(52.,1,0),(60.,1,0),(68.,1,0),(75.,1,0),(60.,0,0),(60.,1,1)]
def all28(m):
    cl,share,parts,holes=clean(m,2)
    if holes or share<.8: return None
    dt=cv2.distanceTransform(cl,cv2.DIST_L2,5);N,E=graph(cl);C=collections.Counter();W=set();n=0;main=None
    if share<.985: W.add('loose')
    for tau,kappa,lam in SK:
        g=G(N.copy(),E).prune(tau,kappa);g.merge(lam,4.0);g.prune(tau,kappa)
        if len(g.E)==0 or len(g.E)==1 and (lambda e:e[2]+N[e[0],2]+N[e[1],2]<2.2*2*e[3])(next(iter(g.E.values()))): C['()']+=len(WAYS);continue
        if len(g.E)>22: return None
        r=tree(g,cl,dt,WAYS)
        if r is None: continue
        if tau==8. and lam==1.5: W|=r[1];main=r[0][2]
        for f in r[0]: C[f]+=1
    return C,W,main
if __name__=='__main__':
    p,n=int(sys.argv[1]),int(sys.argv[2]);lim=float(sys.argv[3]) if len(sys.argv)>3 else 1e9;t0=time.time();N=np.load(S+'work/mask256.npy',mmap_mode='r').shape[0];f=S+f'tal/full_{p}.pkl'
    try: out,done=pickle.load(open(f,'rb'))
    except FileNotFoundError: out,done={},0
    J=list(range(p,N,n))
    while done<len(J) and time.time()-t0<lim:
        i=J[done];done+=1
        try: r=all28(mask(i))
        except Exception: continue
        if r and r[0]: out[i]=(dict(r[0]),sorted(r[1]),r[2])
    pickle.dump((out,done),open(f,'wb'));print(p,done,'of',len(J),len(out),'%.0f s'%(time.time()-t0),flush=True)
