"""Two kinds of figure: a share w built along one axis, the rest by the count. Against the tilt alpha and the memory m, each with one number."""
import sys;sys.path.insert(0,'work')
from base import *;from again import shares;from core import fit1,loglik;from fig_count import forks
ONE={k:np.array([forks(c)==2 for c in forms(k,True)],float) for k in range(5,13)}
def mix(w): return {k:w*ONE[k]+(1-w)*LAW[k] for k in range(6,13)}
fw=lambda O:fit1(lambda w:loglik(O,mix(w)),0.,.99,n=30);fm=lambda O:fit1(lambda m:loglik(O,shares(12,m)),0.,.98,n=22)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];C=E[E['c1.5']==E.cub_t33]
    for n,q in [('all',E),('half 0',E[E.half==0]),('half 1',E[E.half==1])]+[(f,E[E.family==f]) for f in ('human','animal','vessel','symbol')]+[('clear',C)]+[('clear '+f,C[C.family==f]) for f in ('human','animal','vessel','symbol')]:
        O=tab(q);w=fw(O);a=fit_alpha(O);m=fm(O);one=[f'{(O[k]*ONE[k]).sum()/max(O[k].sum(),1):.2f}' for k in range(6,13)]
        # what the forms with more than one axis do among themselves
        R={k:O[k]*(1-ONE[k]) for k in range(8,13)};L={k:LAW[k]*(1-ONE[k])/(LAW[k]*(1-ONE[k])).sum() for k in range(8,13)};F=lambda P:sum((R[k]*np.log(np.maximum(P[k],1e-300))).sum() for k in R);sat=sum((R[k][R[k]>0]*np.log(R[k][R[k]>0]/R[k].sum())).sum()-((R[k]>0).sum()-1)/2 for k in R);un=-sum(R[k].sum()*np.log(len(R[k])-1) for k in R)
        print(f'{n:14s} n {len(q):6d} law {explained(O,LAW):.3f} | w {w:.3f} {explained(O,mix(w)):.3f} | alpha {a:.3f} {explained(O,grow(a,12)):.3f} | m {m:.3f} {explained(O,shares(12,m)):.3f} | one axis by k',*one,f'| the others among themselves, law {(F(L)-un)/(sat-un):.3f}')
