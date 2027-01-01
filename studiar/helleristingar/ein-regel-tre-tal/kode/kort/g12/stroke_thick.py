"""Has thickness a say when the body is as many times broader than a limb? Thirds by thickness (the breadth of a limb against the length of the figure, and the breadth of the whole) inside steps of B; and the three things in one table."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured
Q=pd.read_pickle('v11/Q.pkl');E=measured(Q);E['k']=E.k_t33.astype(int);E['by']=E.source.astype(str)+'|'+E.site.astype(str)
M=pd.concat([pd.read_pickle(f'work/line_body_{a}.pkl') for a in range(4)]).merge(pd.read_parquet('work/D.parquet',columns=['i','id']),on='i');E=E.merge(M[['id','limb','thick','body']],on='id')
def show(q,B=300):
    q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=B);return f"{len(q):5d} held {100*f['held']:3.0f} ({lim(b.held)}) w {f['one']:.2f} ({lim(b.one)})"
J=[]
AN=E.mclass.isin(['caprid','quadruped_other'])
for n,z in (('all',E),('animals',E[AN]),('paintings',E[E.technique=='painting'])):
    for v in ('limb','maxr'):
        t=np.minimum((z.groupby('k')[v].rank(pct=True)*3-1e-9).astype(int),2);J+=[(f'{n}, {v}, third {j+1}',z[t==j]) for j in range(3)]
        for a,b in ((0,2),(2,3),(3,1e9)):
            q=z[(z.B>a)&(z.B<=b)];t=np.minimum((q.groupby('k')[v].rank(pct=True)*3-1e-9).astype(int),2);J+=[(f'   {n}, body {a} to {b}, {v}, third {j+1}',q[t==j]) for j in range(3)]
for (n,_),r in zip(J,Parallel(4)(delayed(show)(q) for _,q in J)): print(f'{n:56s}',r)
print(E[['limb','thick','body','maxr','B']].corr('spearman').round(2).to_string())
