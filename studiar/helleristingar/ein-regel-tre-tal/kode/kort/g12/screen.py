"""On a rock nobody can see which stroke came first. On a screen one can. In sketches from the game Quick, Draw! with six to twelve limbs and three strokes or more: does one stroke carry the whole figure, that is at least nine tenths of the stretches between its joints, and was it the first to be drawn?
usage: screen.py <skip> <to>   reads drawings skip+1 to <to> of each of the 345 words"""
import sys;LO,HI=int(sys.argv[1]),int(sys.argv[2]);sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from others import strokes,sketches,SIZE,TAU,organism
from others import S as SZ
from skel2 import Tree,body
from cubic import reading
from core import code
def read(word,d,key):
    try:
        f,m,share,*_=body(strokes(d),2)
        if share<.8: return None
        t=Tree(f);t.prune(TAU*SZ,1.);ks=[u for u in t.inc if t.inc[u]];k=sum(t.deg(u)==1 for u in ks)
        if not 6<=k<=12: return None
        N=np.array([[u,*t.N[u]] for u in ks],np.float32);E_=np.array([[e[0],e[1],e[2]] for e in t.E.values()],np.float32);cub=reading(N,E_,np.random.default_rng(int(key)%2**32))[0];b=.03;P=[np.c_[s[0],s[1]].astype(float) for s in d];X=np.vstack(P);lo=X.min(0);w=max(np.ptp(X,0).max(),1.);s=(SZ-b*SZ)/w;o=(SIZE-np.ptp(X,0)*s)/2+12;Z=[]
        for p in P: q=(p-lo)*s+o;c=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];u=np.linspace(0,c[-1],max(2,int(c[-1]/3)));Z.append(np.c_[np.interp(u,c,q[:,0]),np.interp(u,c,q[:,1])])
        own=np.zeros(len(P))
        for u,v,L,Q in t.E.values():
            if (t.deg(u)>1)==(t.deg(v)>1): m=Q[:,:2][len(Q)//5:max(len(Q)//5+1,4*len(Q)//5)];D=np.array([np.hypot(*(m[:,None]-z[None]).transpose(2,0,1)).min(1) for z in Z]).argmin(0);np.add.at(own,D,L/len(D))
        return dict(key=key,word=word,n=len(P),k_t33=k,cub_t33=cub,clear=code(N,E_,1.)==cub,long=int(own.argmax()),share=own.max()/max(own.sum(),1e-9))
    except Exception as e: return dict(key=key,word=word,n=0,err=repr(e)[:80])
if __name__=='__main__':
    R=[r for r in Parallel(4,batch_size=40)(delayed(read)(*x) for x in sketches(HI-LO,LO)) if r];R=pd.DataFrame(R);print(f'drawings {LO+1} to {HI} of every word: {len(R)} with six to twelve limbs, errors {int((R.n==0).sum())}');R=R[R.n>=3].reset_index(drop=True);R['row']=[PAIR[k][IX[k][c]]==2 for k,c in zip(R.k_t33,R.cub_t33)];R['count']=[C[SL[k]][ROW[SL[k]]].sum() for k in R.k_t33];R.to_pickle(f'g12/line10/screen_{LO}_{HI}.pkl')
    for n,q in (('all, with doubtful joints',R),('clear',R[R.clear])):
        print(f'{n}: {len(q)} with three strokes or more');c=q.share>=.9
        for m,z in (('one stroke carries the figure',q[c]),('no stroke does',q[~c])):
            f=fits(vec(z));r=np.random.default_rng(1);V_=np.zeros((len(z),N0));V_[np.arange(len(z)),[OFF[k]+IX[k][x] for k,x in zip(z.k_t33,z.cub_t33)]]=1;b=pd.DataFrame([fits(V_[r.integers(len(z),size=len(z))].sum(0)) for _ in range(400)])
            print(f"   {m:32s}{len(z):5d}  rows {int(z.row.sum())}, {100*z.row.mean():.1f} of 100; by the count {z['count'].sum():.0f}, {100*z['count'].mean():.1f}; held {100*f['held']:.0f} ({lim(b.held)}); a fork weighs {f['one']:.2f} ({lim(b.one)}); first to be drawn {int((z.long==0).sum())}, {100*(z.long==0).mean():.1f} of 100, by lot {(1/z.n).sum():.0f}, {100*(1/z.n).mean():.1f}")
