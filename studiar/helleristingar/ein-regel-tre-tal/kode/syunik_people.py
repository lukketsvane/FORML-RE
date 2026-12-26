import sys;sys.path.insert(0,'work')
from base import *
from openw import *
D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)].copy();s=U.source.astype(str)
q=U[s.str.contains('syunik')&(U.catalogue=='anthropomorph')];print('Syunik clear called people',len(q),'mclass',q.mclass.value_counts().to_dict(),'seen',q.seen.value_counts().to_dict() if 'seen' in q else '')
E,M,C,S,Z=sets();CL=E[E['c1.0']==E.cub_t33];print(CL.shape,[c for c in CL.columns][:60])
