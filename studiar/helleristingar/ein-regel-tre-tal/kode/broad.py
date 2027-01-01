"""Does a pair weigh more in a broad body than in a thin one? Within one book, all figures with 6 to 12 limbs, close joints left open: log2 of the weight = a level for the book + b times log2 of the greatest breadth. b = 1 means twice as broad, twice as heavy.
Control: drawings thrown with a known weight, as thick or thin as they come."""
import sys;sys.path.insert(0,'work')
from openw import *
NB=np.arange(-.6,2.21,.1);STEP=.1;L32=LL[::2].astype(np.float32);nw=len(L32)
def cubes(q,by):
    """log likelihood by place, slope and level, for the figures of one book"""
    q=q.sort_values(by);j=q.j.to_numpy();x=np.log2(q.maxr.to_numpy()/.07);g=q[by].astype(str).to_numpy();at=np.r_[0,np.flatnonzero(g[1:]!=g[:-1])+1];o=np.empty((len(at),len(NB),nw),np.float32)
    for bi,b in enumerate(NB):
        s=np.rint(b*x/STEP).astype(int);ix=np.clip(np.arange(nw)[:,None]+s[None],0,nw-1);o[:,bi]=np.add.reduceat(L32[ix,j[None]],at,axis=1).T
    return o
def slope(q,lev='source',by='by',B=200,least=30,seed=3):
    q=q[(q.maxr>.01)].copy();q[by]=q[by].astype(str);n=q[lev].astype(str).value_counts();q=q[q[lev].astype(str).isin(n[n>=least].index)];S=[cubes(g,by) for _,g in q.groupby(q[lev].astype(str))];tot=sum(P.sum(0,dtype=float).max(1) for P in S)
    b0=NB[int(np.argmax(tot))];rng=np.random.default_rng(seed);b=[]
    for _ in range(B): b.append(NB[int(np.argmax(sum(np.tensordot(np.bincount(rng.integers(len(P),size=len(P)),minlength=len(P)).astype(np.float32),P,1).max(1) for P in S)))])
    lo,hi=np.percentile(b,[2.5,97.5]);z=int(np.argmin(abs(NB)));return dict(n=len(q),levels=len(S),b=float(b0),lo=float(lo),hi=float(hi),gain=float(tot.max()-tot[z]))
if __name__=='__main__':
    from joblib import Parallel,delayed
    E,M,C,S,Z=sets();c=E.catalogue;A=c.isin(['caprid','quadruped_other']);T=pd.concat(Z.values());T['source']='one';T['by']=[f'{i//10}' for i in range(len(T))];M['source']='one';M['by']=M.key
    w1=pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[]),columns=['al','k','true','kr','read','c10','c15','c20','maxr','asked']);w1=w1[w1.kr.between(6,12)&w1.c10.notna()].copy();w1['k_t33']=w1.kr;w1['c1.0']=w1.c10;w1['j']=oid(w1);w1=w1[w1.j>=0];w1['source']=w1.al.round(3).astype(str);w1['by']=[f'{i//10}' for i in range(len(w1))]
    J={'animals':E[A],'goats':E[c=='caprid'],'other four-legged':E[c=='quadruped_other'],'people':E[c=='anthropomorph'],'ships':E[c=='bronze_age_ship'],'thrown at equal chance':T,'thrown at known weights':w1[w1.al.between(.1,2)],'real animals and mammals':M}
    R=Parallel(3)(delayed(slope)(q) for q in J.values())
    for n,r in zip(J,R): print(f"{n:26s} n {r['n']:6d} books {r['levels']:3d} | twice as broad: times {2**r['b']:.2f} [{2**r['lo']:.2f} {2**r['hi']:.2f}] | gain {r['gain']:.1f}")
    json.dump({n:r for n,r in zip(J,R)},open('work/broad.json','w'))
    q=E[A&(E.source.astype(str)!='armenia-syunik')];cut=[0,.045,.06,.075,.095,.125,1];print('breadth classes, animals outside Syunik:',[(f'{2*a:.2f}-{2*b:.2f}',say(fit(q[(q.maxr>=a)&(q.maxr<b)],'by',200))) for a,b in zip(cut,cut[1:])])
    q=T;print('thrown:',[(f'{2*a:.2f}-{2*b:.2f}',say(fit(q[(q.maxr>=a)&(q.maxr<b)],None,100))) for a,b in zip(cut,cut[1:]) if ((q.maxr>=a)&(q.maxr<b)).sum()>100])
    q=M[M.set.str.contains('mammal')];print('mammals:',[(f'{2*a:.2f}-{2*b:.2f}',say(fit(q[(q.maxr>=a)&(q.maxr<b)],None,100))) for a,b in ((0,.095),(.095,.125),(.125,1))])
    print('breadth, median: rock animals %.3f, mammals %.3f, goats and kin %.3f'%(2*E[A].maxr.median(),2*q.maxr.median(),2*q[q.name.str.contains('Capra|Ovis|goat|sheep|Rupicapra|Hemitragus|Ammotragus|Pseudois|Oreamnos',case=False,regex=True)].maxr.median()))
