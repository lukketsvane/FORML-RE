import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
from scipy.optimize import minimize_scalar
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E=E[E['c1.0']==E.cub_t33].reset_index(drop=True)
M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.k_t33.between(6,12)];M=M[M['c1.0']==M.cub_t33]
def b(q):
    X=vec(q)
    def f(t):
        o=0
        for k in K: p=LAW[k]*np.exp(-t*PAIR[k]);p=p/p.sum();o-=(X[SL[k]]*np.log(np.maximum(p,1e-300))).sum()
        return o
    return minimize_scalar(f,bounds=(-6,8),method='bounded').x
for n,q in (('ships',E[E.mclass=='bronze_age_ship']),('goats',E[E.mclass=='caprid']),('four-legged',E[E.mclass=='quadruped_other']),('painted',E[E.technique=='painting']),('people',E[E.mclass=='anthropomorph']),('mammals',M[M.set.str.contains('mammal')])): print(n,len(q),'beta %.3f'%b(q))
