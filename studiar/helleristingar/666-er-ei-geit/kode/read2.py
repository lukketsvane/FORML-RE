"""read a carving as straight lines and joints and give its number.
A bend: the line turns one way by more than X degrees in all; turning back is a new bend. A closed ring gives no number."""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode',S+'work']
from matula import *
from skel import figure_graph
import cv2,pickle,time
_M=None
def mask(i):
    global _M
    if _M is None: _M=np.load(S+'work/mask256.npy',mmap_mode='r')
    return np.unpackbits(np.asarray(_M[i])).reshape(256,256)
def even(p,step=1.):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=np.r_[True,np.diff(s)>1e-9];p,s=p[k],s[k]
    if len(p)<2: return p,0.
    t=np.linspace(0,s[-1],max(3,int(round(s[-1]/step))+1));return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],s[-1]
def bends(p,w,X=50.):
    """p: the middle of the line from joint to joint; w: its thickness. -> places of the bends"""
    q,L=even(p.astype(float))
    if L<max(2.2*w,8): return []
    sg=max(1.5,.6*w,.03*L);k=int(3*sg)+1;g=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);g/=g.sum()
    z=np.pad(q,((k,k),(0,0)),mode='reflect',reflect_type='odd');z=np.c_[np.convolve(z[:,0],g,'valid'),np.convolve(z[:,1],g,'valid')]
    d=np.diff(z,axis=0);a=np.unwrap(np.arctan2(d[:,1],d[:,0]));x=np.radians(X)
    # turning points of the direction, with memory: a run counts when it turns by more than X
    out=[];lo=hi=0;run=0;i0=0
    for i in range(1,len(a)):
        if a[i]<a[lo]: lo=i
        if a[i]>a[hi]: hi=i
        if run==0:
            if a[i]-a[lo]>=x: run=1;st=lo;hi=i;out.append([st,i])
            elif a[hi]-a[i]>=x: run=-1;st=hi;lo=i;out.append([st,i])
        elif run==1:
            if a[hi]-a[i]>=x: out[-1][1]=hi;run=-1;out.append([hi,i]);lo=i
        else:
            if a[i]-a[lo]>=x: out[-1][1]=lo;run=1;out.append([lo,i]);hi=i
    if out:
        out[-1][1]=hi if run==1 else lo
    # place of a bend: where half of its turning is done
    P=[]
    for s,e in out:
        h=(a[s]+a[e])/2;j=s+int(np.argmin(np.abs(a[s:e+1]-h)));P.append(z[min(j,len(z)-1)])
    return P
def read(m,tau=8.,kappa=.5,lam=1.5,X=50.):
    g,cl,share,parts,holes=figure_graph(m,tau=tau,kappa=kappa,lam=lam,fill=False);N=g.N;E=[];A={u:[] for u in g.inc if g.inc[u]};xy={u:N[u,:2] for u in A};c=10**6
    if share<.9: return dict(why='pieces',cl=cl)
    if holes: return dict(why='ring',cl=cl)
    if not g.E:                                                                    # one blob
        A={0:[]};ys,xs=np.nonzero(cl);return dict(A=A,xy={0:np.array([xs.mean(),ys.mean()])},E=[],cl=cl,why='dot')
    for e in g.E.values():
        if e[0]==e[1]: return dict(why='ring',cl=cl)
    if len(g.E)==1:                                                                # a line or a dot
        e=next(iter(g.E.values()));L=e[2]+N[e[0],2]+N[e[1],2]
        if L<2.2*2*e[3]: ys,xs=np.nonzero(cl);return dict(A={0:[]},xy={0:np.array([xs.mean(),ys.mean()])},E=[],cl=cl,why='dot')
    for e in g.E.values():
        u,v,L,r,p=e;p=np.asarray(p,float)
        if np.hypot(*(p[0]-N[u,:2]))>np.hypot(*(p[-1]-N[u,:2])): p=p[::-1]
        q,tot=even(np.vstack([N[u,:2],p,N[v,:2]]));ds=np.linspace(0,tot,len(q));lo=N[u,2]*.8 if g.deg(u)>2 else 0;hi=tot-(N[v,2]*.8 if g.deg(v)>2 else 0);k=(ds>=lo)&(ds<=hi);q2=q[k] if k.sum()>=4 else q
        B=bends(q2,2*r,X);w=u
        for b in B: c+=1;A.setdefault(w,[]).append(c);A[c]=[w];xy[c]=b;w=c
        A[w].append(v);A[v].append(w);E.append((u,v,B))
    if len({len(A)-1,sum(map(len,A.values()))//2})>1: return dict(why='ring',cl=cl)
    return dict(A=A,xy=xy,E=E,cl=cl,why='ok')
def look(rows,out,cols=10,cell=230,**kw):
    I=np.full((-(-len(rows)//cols)*(cell+24),cols*cell,3),255,np.uint8);f=(cell-14)/268
    for j,i in enumerate(rows):
        R=read(mask(i),**kw);y,x=(j//cols)*(cell+24),(j%cols)*cell;m=cv2.resize(R['cl'].astype(np.float32),(cell-14,cell-14),interpolation=cv2.INTER_AREA);T=I[y+5:y+5+cell-14,x+7:x+7+cell-14];T[:]=(255-m[:,:,None]*np.array([70,60,60])).astype(np.uint8);t=R['why']
        if 'A' in R:
            k,u0=name(R['A']) if len(R['A'])<40 else (None,None);t=f'{k}' if k else 'big'
            P={u:np.round(p*f).astype(int) for u,p in R['xy'].items()}
            for u in R['A']:
                for v in R['A'][u]: cv2.line(T,tuple(int(z) for z in P[u]),tuple(int(z) for z in P[v]),(30,30,200),2,cv2.LINE_AA)
            for u,p in P.items(): cv2.circle(T,tuple(int(z) for z in p),4 if u!=u0 else 7,(200,90,20) if len(R['A'][u])==2 else (0,0,0),-1,cv2.LINE_AA)
        cv2.putText(I,t,(x+6,y+cell+12),0,.62,(0,0,160),2,cv2.LINE_AA);cv2.putText(I,str(i),(x+cell-60,y+cell+12),0,.38,(120,120,120),1,cv2.LINE_AA)
    cv2.imwrite(out,I)
if __name__=='__main__':
    t0=time.time();r=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1);D=np.load(S+'work/mask256.npy',mmap_mode='r').shape[0];rows=sorted(r.choice(D,80,replace=False));look(rows,S+'tal/look.png');print('%.1f s'%(time.time()-t0))
