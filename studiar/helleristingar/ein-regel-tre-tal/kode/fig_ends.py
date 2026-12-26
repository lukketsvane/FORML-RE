"""End sheets. Front: every clear figure with six to twelve limbs. Back: as many thrown by the rule, with as many limbs each. Grey, all limbs on one line; black, the others. Two pages each."""
import sys,pickle;sys.path.insert(0,'work')
import cv2
from draw import *
from base import pd,usable,np
from matplotlib.path import Path
from matplotlib.collections import LineCollection
from weight import PAIR,IX
from draw import paths
from geom import polys
NX,NY,W,H=53,75,150.,212.3;PIT=W/NX;GREY='#a6a6a6'
area=lambda p:.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
def lite(P,tol=.012):
    o=[]
    for p in P:
        q=cv2.approxPolyDP((np.asarray(p,float)*4096).astype(np.int32)[:,None],tol*4096,True)[:,0]/4096.
        if len(q)>=3 and abs(area(q))>.0006: o.append(q)
    return o or [np.asarray(P[0],float)]
def where(i): p,q=divmod(i,NX*NY);return p,(q%NX+.5)*PIT,H-(q//NX+.5)*PIT
def sheet(name,items,line=False):
    F=[page(W,H) for _ in range(2)];A=[canvas(f) for f in F];B={(p,r):([],[]) for p in (0,1) for r in (0,1)}
    for i,(r,P) in enumerate(items):
        p,x,y=where(i);X=np.vstack(P);lo,hi=X.min(0),X.max(0);z=PIT*(.86 if line else .9)/(hi-lo).max();c=(lo+hi)/2
        for q in P:
            q=(np.asarray(q)-c)*z+[x,y]
            if line: B[p,r][0].append(q)
            else: B[p,r][0].append(np.r_[q,q[:1]]);B[p,r][1].extend([Path.MOVETO]+[Path.LINETO]*(len(q)-1)+[Path.CLOSEPOLY])
    for (p,r),(V,C) in B.items():
        if not V: continue
        col=GREY if r else INK
        if line: A[p].add_collection(LineCollection(V,colors=col,linewidths=.6,capstyle='round'))
        else: A[p].add_patch(PathPatch(Path(np.vstack(V),C),facecolor=col,edgecolor='none'))
    for p in (0,1): F[p].savefig(f'work/figs/{name}{p+1}.pdf');F[p].savefig(f'work/figs/{name}{p+1}.png',dpi=130)
OFF={22192:lambda c:c[1]<-.33,8034:lambda c:c[1]>.24}   # a printed number beside the figure
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)&~D.i.isin([59926,1011,93837,99188,99147,99150,14309,10721,81116])].copy();E['row']=[int(PAIR[int(k)][IX[int(k)][c]]==2) for k,c in zip(E.k_t33,E.cub_t33)]
    if 'front' in sys.argv:
        E=E.sample(frac=1,random_state=2).sort_values(['k_t33','row'],ascending=[True,False],kind='stable');P=paths()
        def norm(fid): C=[np.asarray(c,float)*[1,-1] for q in P[fid][1:] for c in polys(q)];X=np.vstack(C);lo,hi=X.min(0),X.max(0);return [(c-(lo+hi)/2)/(hi-lo).max() for c in C]
        def seen(i,fid): C=norm(fid);return [c for c in C if not (i in OFF and OFF[i]((c.min(0)+c.max(0))/2))]
        sheet('ends_front',[(r,lite(seen(i,f))) for i,f,r in zip(E.i,E.id,E.row)]);print(len(E),'figures, on one line',int(E.row.sum()))
    if 'back' in sys.argv:
        R=sum((pickle.load(open(f'work/thrown_{a}.pkl','rb')) for a in range(3)),[]);R=[r for r in R if r[1] is not None];r=np.random.default_rng(3);o=sorted(r.permutation(len(R)),key=lambda j:(R[j][0],R[j][1]!=2));sheet('ends_back',[(int(R[j][1]==2),R[j][2]) for j in o],line=True);print(len(R),'thrown, on one line',sum(x[1]==2 for x in R))
