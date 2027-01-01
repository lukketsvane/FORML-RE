import sys;sys.path.insert(0,'work')
from broad import *
E,M,C,S,Z=sets();T=pd.concat(Z.values(),ignore_index=True);T['cub_t33']=T.read;cl=lambda q:q[q['c1.0']==q.cub_t33]
E['solid']=(E.parts==1)&(E.holes==0)&(E.rough<np.inf)
print('rough quantiles',E.rough.quantile([.1,.25,.5,.75,.9]).round(3).tolist(),'holes=0',(E.holes==0).mean(),'parts=1',(E.parts==1).mean())
A=cl(E[E.mclass.isin(['caprid','quadruped_other'])]);sy=A.source.astype(str)=='armenia-syunik';cut=[0,.045,.06,.075,.095,.125,1]
def cls(q,by='by'): return ' '.join(f"{2*a:.2f}+: {(lambda z:'%.2f [%.2f %.2f] (%d)'%(z['w'],z['lo'],z['hi'],z['n']))(fit(q[(q.maxr>=a)&(q.maxr<b)],by,100))}" if ((q.maxr>=a)&(q.maxr<b)).sum()>14 else f'{2*a:.2f}+: -' for a,b in zip(cut,cut[1:]))
for t in (np.inf,1.6,1.45):
    q=A[(A.parts==1)&(A.holes==0)&(A.rough<t)];s=sy.reindex(q.index);print('rough <',t,'| outside Syunik',cls(q[~s]));r=slope(q,least=20,B=100);print(f"     twice as broad, within books: times {2**r['b']:.2f} [{2**r['lo']:.2f} {2**r['hi']:.2f}] n {r['n']} books {r['levels']}")
    z=q[~s&(q.k_t33==6)];print('     six limbs',[(int(((z.maxr>=a)&(z.maxr<b)).sum()),int(sum(PAIR[6][IX[6][x]]==3 for x in z[(z.maxr>=a)&(z.maxr<b)].cub_t33))) for a,b in zip(cut,cut[1:])])
