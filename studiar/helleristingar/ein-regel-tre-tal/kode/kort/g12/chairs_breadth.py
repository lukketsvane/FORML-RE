"""How much of what a fork weighs in chairs may be breadth alone? Figures thrown by the count were drawn with strokes of every breadth and read by the program (crowd4, a7_more, drawn). Beside every chair of a set are laid the eight of them with as many limbs that are nearest to it in breadth. What does a fork weigh in those? Seen afterwards."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pickle,glob,cv2
from weight import *
from final import measure
cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked'];w1=sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[])
Z=pd.concat([pd.read_pickle('work/more.pkl')[cols],pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=cols).query('al==.5'),pd.DataFrame(w1,columns=cols).query('al==1')],ignore_index=True)
Z=Z[Z.kr.between(6,12)];Z=Z.assign(k_t33=Z.kr.astype(int),cub_t33=Z['read']);Z=Z[[c in IX[k] for c,k in zip(Z.cub_t33,Z.k_t33)]].reset_index(drop=True)
A=pd.read_parquet('work/chairs_thick.parquet');N=pd.read_pickle('work/chairs9.pkl');N=N[N.k.between(6,12)].rename(columns={'cub':'cub_t33','k':'k_t33'});N['k_t33']=N.k_t33.astype(int)
N['maxr']=[measure((cv2.imread(f'ext/museum/cut/{m}_{i}.png',0)<128).astype(np.uint8),lims=False)['maxr'] for m,i in zip(N.museum,N.id)]
def own(q,B=4000):
    H=np.array([vec(q.iloc[[i]]) for i in range(len(q))]);X=np.random.default_rng(3).multinomial(len(H),np.ones(len(H))/len(H),size=B)@H;return float(W[best(vec(q))]),np.percentile(W[np.argmax(X@LT.T,1)],[2.5,97.5])
def beside(q,n=8,B=4000):
    r=np.random.default_rng(1);pool={k:g.reset_index(drop=True) for k,g in Z.groupby('k_t33')};H=[]
    for k,m in zip(q.k_t33,q.maxr):
        g=pool[k];v=np.zeros((n,N0))
        for a,i in enumerate(np.argsort(abs(np.log(g.maxr.to_numpy()/m)))[:n]): v[a,OFF[k]+IX[k][g.cub_t33[i]]]=1
        H.append(v)
    H=np.array(H);m=len(H);b=[W[best(H[r.integers(m,size=m),r.integers(n,size=m)].sum(0))] for _ in range(B)];return float(W[best(H.sum((0,1)))]),np.percentile(b,[2.5,97.5])
print('thrown and read',len(Z),'the broadest',round(2*Z.maxr.max(),3))
for n,q in (('first set',A),('second set',N),('second, before 1925',N[~N.new]),('second, since 1925',N[N.new])):
    a,(lo,hi)=own(q);b,(l,h)=beside(q);print(f'{n:20s} {len(q):3d} chairs, middle breadth {2*q.maxr.median():.3f} of the length: a fork weighs {a:.2f} ({lo:.2f} to {hi:.2f}); thrown by the count and as broad {b:.2f} ({l:.2f} to {h:.2f})')
