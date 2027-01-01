import sys;sys.path.insert(0,'work')
from broad import *
import os
E,M,C,S,Z=sets();c=E.catalogue;T=pd.concat(Z.values(),ignore_index=True);T['cub_t33']=T.read;cl=lambda q:q[q['c1.0']==q.cub_t33];Tc=cl(T)
print('chairs cols',C.columns.tolist())
for f in ('o_chairs','o_chairs_open','o_chairs_v2'):
    if os.path.exists(f'work/{f}.parquet'): x=pd.read_parquet(f'work/{f}.parquet');print(f,x.columns.tolist(),len(x))
A=cl(E[E.mclass.isin(['caprid','quadruped_other'])]);sy=A.source.astype(str)=='armenia-syunik'
cut=[0,.045,.06,.075,.095,.125,1]
def cls(q,by=None): return ' '.join(f"{2*a:.2f}+: {(lambda z:'%.2f [%.2f %.2f] (%d)'%(z['w'],z['lo'],z['hi'],z['n']))(fit(q[(q.maxr>=a)&(q.maxr<b)],by,100))}" if ((q.maxr>=a)&(q.maxr<b)).sum()>14 else f'{2*a:.2f}+: -' for a,b in zip(cut,cut[1:]))
print('Syunik, clear',cls(A[sy],'by'));al=A.source.astype(str).str.contains('altai|kalbak|kyzyl');print('Altai, clear',cls(A[al],'by'));ind=A.source.astype(str).str.contains('manp|hodar|thalpan|indus');print('Indus, clear',cls(A[ind],'by'))
print('goats clear outside Syunik',cls(A[~sy&(A.mclass=='caprid')],'by'));print('others clear outside Syunik',cls(A[~sy&(A.mclass=='quadruped_other')],'by'))
p=A.technique=='painting';print('carved outside Syunik',cls(A[~sy&~p],'by'));print('painted',cls(A[p],'by'))
solid=pd.read_parquet('work/D.parquet',columns=['id','holes']) if 'holes' in pd.read_parquet('work/D.parquet').columns else None
n=A.source.astype(str).value_counts();big=n[n>=60].index
for s in big: q=A[A.source.astype(str)==s];r=slope(q,least=20,B=60);print(f"  {s[:30]:30s} n {len(q)} times {2**r['b']:.2f} [{2**r['lo']:.2f} {2**r['hi']:.2f}]")
# only six limbs: a plain count, no model
q=A[(A.k_t33==6)&~sy];print('six limbs, animals outside Syunik, three pairs of all:',[(f'{2*a:.2f}+',int(((q.maxr>=a)&(q.maxr<b)).sum()),int(sum(PAIR[6][IX[6][t]]==3 for t in q[(q.maxr>=a)&(q.maxr<b)].cub_t33))) for a,b in zip(cut,cut[1:])])
q=Tc[(Tc.k_t33==6)];print('six limbs, thrown:',[(f'{2*a:.2f}+',int(((q.maxr>=a)&(q.maxr<b)).sum()),int(sum(PAIR[6][IX[6][t]]==3 for t in q[(q.maxr>=a)&(q.maxr<b)].cub_t33))) for a,b in zip(cut,cut[1:])])
# solid only: one piece, no holes, smooth edge
D=pd.read_parquet('work/D.parquet');print([x for x in D.columns if x in ('holes','rough','solid','parts','share','edge','smooth')],D.columns.tolist()[:60])
