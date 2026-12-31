"""read2 with thick ends read as ends: a round head or a club at the end of a line is no bend"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode',S+'work']
import read2;from read2 import *
def trim(q,r,free_a,free_b):
    """cut a line at the middle of the blob it ends in. q: points one pixel apart, r: half thickness at each"""
    n=len(q);a,b=0,n
    if n<8: return q
    med=np.median(r[n//5:-(n//5)] if n>10 else r)
    for end in (0,1):
        if not (free_a if end==0 else free_b): continue
        k=max(4,int(.4*n));part=r[:k] if end==0 else r[::-1][:k];j=int(part.argmax());R=part[j]
        cut=max(j,int(round(.5*med))) if R>1.25*med and j<=1.3*R+2 else int(round(.5*med))   # club or round head at the very end: to its middle; plain end: half a thickness; a corner is no club
        cut=min(cut,int(.35*n))
        if end==0: a=cut
        else: b=n-cut
    return q[a:b] if b-a>=6 else q
def read(m,tau=8.,kappa=.5,lam=1.5,X=60.,why=True):
    g,cl,share,parts,holes=figure_graph(m,tau=tau,kappa=kappa,lam=lam,fill=False);N=g.N;E=[];A={u:[] for u in g.inc if g.inc[u]};xy={u:N[u,:2] for u in A};c=10**6
    if share<.9: return dict(why='pieces',cl=cl)
    if holes: return dict(why='ring',cl=cl)
    dt=cv2.distanceTransform(cl,cv2.DIST_L2,5)
    def dot(): ys,xs=np.nonzero(cl);return dict(A={0:[]},xy={0:np.array([xs.mean(),ys.mean()])},E=[],cl=cl,why='ok',path=[])
    if not g.E: return dot()
    for e in g.E.values():
        if e[0]==e[1]: return dict(why='ring',cl=cl)
    if len(g.E)==1:
        e=next(iter(g.E.values()));L=e[2]+N[e[0],2]+N[e[1],2]
        if L<2.2*2*e[3]: return dot()
    path=[]
    for e in g.E.values():
        u,v,L,r,p=e;p=np.asarray(p,float)
        if np.hypot(*(p[0]-N[u,:2]))>np.hypot(*(p[-1]-N[u,:2])): p=p[::-1]
        q,tot=even(np.vstack([N[u,:2],p,N[v,:2]]));ds=np.linspace(0,tot,len(q));lo=N[u,2]*.8 if g.deg(u)>2 else 0;hi=tot-(N[v,2]*.8 if g.deg(v)>2 else 0);k=(ds>=lo)&(ds<=hi);q2=q[k] if k.sum()>=4 else q
        H,W=dt.shape;rr=dt[np.clip(q2[:,1].round().astype(int),0,H-1),np.clip(q2[:,0].round().astype(int),0,W-1)];q3=trim(q2,rr,g.deg(u)==1,g.deg(v)==1)
        B=bends(q3,2*float(np.median(rr)),X);w=u
        for b in B: c+=1;A.setdefault(w,[]).append(c);A[c]=[w];xy[c]=b;w=c
        A[w].append(v);A[v].append(w);E.append((u,v,B));path.append(q)
    if len({len(A)-1,sum(map(len,A.values()))//2})>1: return dict(why='ring',cl=cl)
    return dict(A=A,xy=xy,E=E,cl=cl,why='ok',path=path)
def look3(rows,out,**kw):
    read2.read=read;read2.look(rows,out,**kw)
