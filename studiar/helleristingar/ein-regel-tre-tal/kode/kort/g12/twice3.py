"""The weights of Table 1 once more, when only one is kept of every carving that stands twice (g12/twice_yes.csv, judged by eye from the drawings of twice2.py; the doubtful ones are struck out too)"""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
from weight import *
Y=pd.read_csv('g12/twice_yes.csv');P={}
def root(i):
    while P.setdefault(i,i)!=i: i=P[i]
    return i
def join(q):
    P.clear()
    for a,b in zip(q.a,q.b): P[max(root(a),root(b))]=min(root(a),root(b))
    return {i for i in list(P) if root(i)!=i}
sure=join(Y[Y.sure==1]);out=join(Y);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[E.k_t33.between(6,12)&(E['c1.0']==E.cub_t33)]
Q=pd.read_pickle('v11/Q.pkl');MAN=['anthropomorph','hunter_warrior'];S={'all':E,'people whose names stand':E[E.id.isin(Q[Q.mclass.isin(MAN)].id)],'people, all clear ones':E[E.catalogue.isin(MAN)],'goats':E[E.mclass=='caprid'],'other four-legged':E[E.mclass=='quadruped_other'],'ships':E[E.mclass=='bronze_age_ship'],'paintings':E[E.technique=='painting']}
if __name__=='__main__':
    print(len(Y[Y.sure==1]),'pairs are one carving twice and',len(Y[Y.sure==0]),'may be;',len(sure),'figures too many, with the doubtful ones',len(out),'of',len(E))
    J=[(n,q) for n,q0 in S.items() for q in (q0,q0[~q0.id.isin(out)])];R=Parallel(4)(delayed(kind)(n,q,'by',400) for n,q in J)
    for (n,a),(_,b),(_,x),(_,y) in zip(R[::2],R[1::2],J[::2],J[1::2]): print(f"{n:26s} {len(x):5d} figures, {len(x)-len(y):3d} out | weight {a['w']:.2f} -> {b['w']:.2f} | limits {a['lo']:.2f} to {a['hi']:.2f} -> {b['lo']:.2f} to {b['hi']:.2f} | {100*sum(PAIR[int(k)][IX[int(k)][c]]==2 for k,c in zip(x.k_t33,x.cub_t33))/len(x):.1f} -> {100*sum(PAIR[int(k)][IX[int(k)][c]]==2 for k,c in zip(y.k_t33,y.cub_t33))/len(y):.1f} rows of 100, by the count {100*sum(LAW[int(k)][PAIR[int(k)]==2].sum() for k in y.k_t33)/len(y):.1f}")
    T=E[E.technique=='painting'];br=E.source.astype(str).str.contains('brandberg');Z={'paintings not from the Brandberg':E[(E.technique=='painting')&~br],'people whose names stand, not from Namibia':S['people whose names stand'].query("country!='NA'")}
    for n,q in Z.items():
        a,b=(kind(n,x,'by',400)[1] for x in (q,q[~q.id.isin(out)]));print(f"{n:42s} {len(q):4d} figures, {q.id.isin(out).sum():2d} out | weight {a['w']:.2f} -> {b['w']:.2f}")
