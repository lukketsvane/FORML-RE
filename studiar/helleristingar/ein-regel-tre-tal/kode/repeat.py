"""The same carving drawn twice: how much of the reading survives a second recorder?"""
import sys;sys.path.insert(0,'work')
from base import *
rng=np.random.default_rng(5);D=pd.read_parquet('work/D.parquet');M=D.set_index('id');P=pd.read_csv('/home/user/FORML-RE/studiar/helleristingar/utforskingar/hender/dobbeltregistreringar.csv');P=P[P.figur_a.isin(M.index)&P.figur_b.isin(M.index)]
A=M.loc[P.figur_a];B=M.loc[P.figur_b];ok=(A.share.to_numpy()>=.8)&(B.share.to_numpy()>=.8);ka,kb=A.k_t33.to_numpy(),B.k_t33.to_numpy();s=P.slag.to_numpy();same=A.cub_t33.to_numpy()==B.cub_t33.to_numpy()
# stranger rate: same recorder class, same k, from anywhere in the archive
F=D[(D.source.str.startswith('archive:'))&usable(D)&~D.dup]
for n in ('same teikning','uklar','uavhengig'):
    m=(s==n)&ok;r=np.corrcoef(np.log(ka[m]),np.log(kb[m]))[0,1];q=m&(ka==kb)&(ka>=6)&(ka<=12);e=[]
    for k in ka[q]: c=F[F.k_t33==k].cub_t33.value_counts(normalize=True);e.append((c**2).sum())
    print(f'{n:16s} pairs {m.sum():4d} r log tips {r:.2f} same number {np.mean(ka[m]==kb[m]):.2f} within one {np.mean(abs(ka[m]-kb[m])<=1):.2f} same form {same[m].mean():.2f} | k 6-12 and same number: {q.sum():3d} pairs, same form {same[q].mean():.2f}, two strangers {np.mean(e):.2f}, law {np.mean([(LAW[k]**2).sum() for k in ka[q]]):.2f}')
m=(s=='uavhengig')&ok;v=np.array([(a.forks_t33/ (a.k_t33/4)) for a in (A[m],B[m])]);print('mean tips a b',ka[m].mean(),kb[m].mean())
