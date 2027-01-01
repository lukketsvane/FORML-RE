"""The same with clear figures only, and real animals and chairs against lines thrown at equal chance that are as broad and have as many limbs."""
import sys;sys.path.insert(0,'work')
from broad import *
E,M,C,S,Z=sets();c=E.catalogue;T=pd.concat(Z.values(),ignore_index=True);T['cub_t33']=T.read
cl=lambda q:q[q['c1.0']==q.cub_t33]
A=cl(E[E.mclass.isin(['caprid','quadruped_other'])]);Tc=cl(T);Mm=M[M.set.str.contains('mammal')];Mo=M[~M.set.str.contains('mammal|plant')]
print('thrown, clear',len(Tc),'of',len(T))
Tc2=Tc.copy();Tc2['source']='one';Tc2['by']=[f'{i//5}' for i in range(len(Tc2))]
for n,q,l in (('animals, clear',A,20),('people, clear',cl(E[E.mclass=='anthropomorph']),20),('thrown, clear',Tc2,20)):
    r=slope(q,least=l,B=150);print(f"{n:18s} n {r['n']:5d} books {r['levels']:3d} | twice as broad: times {2**r['b']:.2f} [{2**r['lo']:.2f} {2**r['hi']:.2f}] gain {r['gain']:.1f}")
cut=[0,.045,.06,.075,.095,.125,1]
def cls(q,by=None): return ' '.join(f"{2*a:.2f}+: {(lambda z:'%.2f [%.2f %.2f] (%d)'%(z['w'],z['lo'],z['hi'],z['n']))(fit(q[(q.maxr>=a)&(q.maxr<b)],by,100))}" if ((q.maxr>=a)&(q.maxr<b)).sum()>14 else f'{2*a:.2f}+: -' for a,b in zip(cut,cut[1:]))
print('clear, by breadth: thrown',cls(Tc));print('   animals outside Syunik',cls(A[A.source.astype(str)!='armenia-syunik'],'by'));print('   mammals',cls(cl(Mm)));print('   other real animals',cls(cl(Mo)));print('   people',cls(cl(E[E.mclass=='anthropomorph']),'by'))
def match(q,P,B=200,seed=1):
    """the weight read from thrown lines with the same breadths (nearest eight in log breadth, same number of limbs)"""
    r=np.random.default_rng(seed);pool={k:g for k,g in P.groupby('k_t33')};ix=[];far=[]
    for k,m in zip(q.k_t33,q.maxr):
        g=pool.get(k)
        if g is None: continue
        d=abs(np.log(g.maxr.to_numpy()/m));o=np.argsort(d)[:8];ix.append(g.j.to_numpy()[o]);far.append(d[o].mean())
    I=np.array(ix);b=[W[int(np.argmax(LL[:,I[np.arange(len(I)),r.integers(8,size=len(I))][r.integers(len(I),size=len(I))]].sum(1)))] for _ in range(B)];return W[int(np.argmax(LL[:,I.ravel()].sum(1)))],np.percentile(b,[2.5,97.5]),np.exp(np.mean(far))
three=lambda q:(int((q.k_t33==6).sum()),sum(PAIR[6][IX[6][t]]==3 for t in q[q.k_t33==6].cub_t33))
for n,q in (('mammals',Mm),('other real animals',Mo),('chairs',C),('rock animals',E[c.isin(['caprid','quadruped_other'])]),('people',E[c=='anthropomorph']),('painted',E[E.technique=='painting']),('ships',E[c=='bronze_age_ship'])):
    if 'maxr' not in q: continue
    a=fit(q,'by' if 'by' in q else None,100);w,ci,f=match(q,T);u=cl(q);w2,ci2,f2=match(u,Tc);a2=fit(u,'by' if 'by' in u else None,100)
    print(f"{n:20s} ALL {a['w']:.2f} [{a['lo']:.2f} {a['hi']:.2f}] against thrown {w:.2f} [{ci[0]:.2f} {ci[1]:.2f}] (off x{f:.2f}) | CLEAR {a2['w']:.2f} [{a2['lo']:.2f} {a2['hi']:.2f}] n {a2['n']} against thrown {w2:.2f} [{ci2[0]:.2f} {ci2[1]:.2f}] (off x{f2:.2f}) | six limbs clear {three(u)}",flush=True)
b=Tc[(Tc.k_t33==6)];print('thrown clear six limbs by breadth:',[(f'{2*x:.2f}+',len(z),sum(PAIR[6][IX[6][t]]==3 for t in z.cub_t33)) for x,y in zip(cut,cut[1:]) for z in [b[(b.maxr>=x)&(b.maxr<y)]]])
b=T[(T.k_t33==6)&T.cub_t33.isin(IX[6])];print('thrown all six limbs by breadth:',[(f'{2*x:.2f}+',len(z),sum(PAIR[6][IX[6][t]]==3 for t in z.cub_t33)) for x,y in zip(cut,cut[1:]) for z in [b[(b.maxr>=x)&(b.maxr<y)]]])
for n,q in (('mammals',Mm),('chairs',C)): b=q[q.k_t33==6];print(n,'all six limbs',three(q),'half breadth median %.3f'%q.maxr.median() if 'maxr' in q else '')
