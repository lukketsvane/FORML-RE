"""All the forms with twelve limbs, each as large as it is common: the hull of a figure covers as much paper as its share by the count. The row is grey, and the one that has not been found stands ringed in the middle."""
import sys,os,pickle;sys.path.insert(0,'work')
from draw import *
import cut,cv2
from base import forms
from scipy.signal import fftconvolve
from scipy.spatial import ConvexHull
from matplotlib.patches import Circle
from mirrors import ways,dfact
from trees import parse
K=12;W,H=141,158;PX=4;PAD=40;SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1;T0=int(sys.argv[2]) if len(sys.argv)>2 else 0;SHARE=float(sys.argv[3]) if len(sys.argv)>3 else .92
F=sorted(forms(K,True),key=lambda c:-ways(c,K));sh=np.array([ways(c,K)/dfact(K) for c in F]);assert abs(sh.sum()-1)<1e-9
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
row=[pairs(c)==2 for c in F];assert sum(row)==1
def shapes():
    f=f'work/size_{SEED}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    S=[]
    for c in F:
        best=None
        for t in range(6):
            g=np.random.default_rng(cut.seed(c,SEED,t));q=cut.lay(c,g,spread=1.2,tries=500,w=(.036,.042),bend=.26,shape=1.05)
            if q is None: continue
            P,*_=cut.trace(q[0],q[1],g,rough=1.25);h=ConvexHull(np.vstack(P));x=4*np.pi*h.volume/h.area**2
            if best is None or x>best[0]: best=(x,P,h.volume)
        S.append(best[1:])
    pickle.dump(S,open(f,'wb'));return S
S=shapes();h_,w_=H*PX+2*PAD,W*PX+2*PAD
def turned(n,total,q):
    P,a=S[n];s=np.sqrt(sh[n]*total/a);th=q.uniform(0,2*np.pi) if n<len(S)-1 else 0;R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);L=[p@R.T*s*PX*[1,-1] for p in P];X=np.vstack(L);lo=X.min(0);m=int(np.ceil(np.ptp(X,0).max()))+3;M=np.zeros((m,m),np.uint8)
    for p in L: cv2.fillPoly(M,[np.round(p-lo+1).astype(np.int32)],1)
    return dict(n=n,L=[p-lo+1 for p in L],M=M,s=s)
def empty(): o=np.ones((h_,w_),np.uint8);o[PAD:-PAD,PAD:-PAD]=0;cv2.circle(o,(w_//2,h_//2),int(6.4*PX),1,-1);return o
def lay_down(occ,n,total,q,tries,want):
    """the best of some turns: where it touches most, or where it has most room"""
    best=None
    if want=='touch': A=cv2.GaussianBlur(occ.astype(np.float32),(0,0),PX*3.2)
    else: A=np.minimum(cv2.distanceTransform(1-occ,cv2.DIST_L2,5),PX*9.)**.7
    for t in range(tries):
        o=turned(n,total,q);g=max(1,int(round(PX*(.75+.5*min(1,o['s']/30)))));O=cv2.dilate(occ,np.ones((2*g+1,)*2,np.uint8)).astype(np.float32);fl=o['M'][::-1,::-1].astype(np.float32);free=fftconvolve(O,fl,'valid')<.5
        if not free.any(): continue
        c=fftconvolve(A,fl,'valid')/o['M'].sum();c[~free]=-1
        if want=='touch': c=c+q.uniform(0,.02,c.shape)*(c>-1)
        y,x=np.unravel_index(np.argmax(c),c.shape)
        if best is None or c[y,x]>best[0]: best=(c[y,x],dict(o,x=x,y=y))
    return best and best[1]
def mark(occ,o,v=1): m=o['M'].shape;z=occ[o['y']:o['y']+m[0],o['x']:o['x']+m[1]];z[o['M']>0]=v
def pack(total,q):
    occ=empty();out=[]
    for n in range(len(S)-1):
        o=lay_down(occ,n,total,q,10 if n<12 else 16,'touch')
        if o is None: return None
        mark(occ,o);out.append(o)
    for rnd in range(4):                                   # then each is lifted and set down again where there is most room
        for i in sorted(range(len(out)),key=lambda i:-out[i]['n']+q.uniform(-6,6)):
            mark(occ,out[i],0);o=lay_down(occ,out[i]['n'],total,q,12,'room') or out[i];mark(occ,o);out[i]=o
    hole=cv2.distanceTransform(1-occ,cv2.DIST_L2,5).max()/PX;o=turned(len(S)-1,total,q);o.update(x=w_//2-np.vstack(o['L'])[:,0].max()/2,y=h_//2-np.vstack(o['L'])[:,1].max()/2);return out+[o],hole
if __name__=='__main__':
    total=W*H*SHARE;A=None
    while A is None:
        A=pack(total,np.random.default_rng((SEED,T0)))
        if A is None: total*=.97
    A,hole=A;print('forms',len(F),'share of the page',round(total/W/H,3),'widest hole',round(2*hole,1),'mm, largest',round(sh[0],4),'smallest one in',round(1/sh[-1]))
    fig=page(W,H);ax=canvas(fig)
    for o in A:
        Q=[np.c_[(p[:,0]+o['x']-PAD)/PX,H-(p[:,1]+o['y']-PAD)/PX] for p in o['L']];ax.add_patch(PathPatch(cut.path(Q),facecolor='#8f8f8f' if row[o['n']] else INK,edgecolor='none',lw=0));Z=np.vstack(Q)
    c=(Z.min(0)+Z.max(0))/2;ax.add_patch(Circle(c,3.5,facecolor='none',edgecolor=INK,lw=.7));N='work/figs/size'+(f'_{SEED}_{T0}' if len(sys.argv)>1 else '');fig.savefig(N+'.pdf');fig.savefig(N+'.png',dpi=110)
