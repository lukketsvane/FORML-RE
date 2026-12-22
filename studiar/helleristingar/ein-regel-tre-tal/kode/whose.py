"""Does the habit 'beside the last limb' belong to the step or to the figure? Drawings 1-120 of every word; exploration, after the sealed test was read."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from scipy.optimize import minimize
A=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);A=A[A.known==1].copy()
A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];A['nb']=[sum(r[2] for r in R) for R in A.R];A['n_']=[len(R) for R in A.R];A['p']=A.nb/A.n_
G=[(g.b.values,g.p.values) for _,g in A.groupby('key')];sg=lambda x:1/(1+np.exp(-x))
L=lambda m,b,p:np.prod(np.where(b==1,m+(1-m)*p,(1-m)*(1-p)))
one=minimize(lambda x:-sum(np.log(L(sg(x[0]),*g)) for g in G),[-1.],method='Nelder-Mead');m=sg(one.x[0])
two=minimize(lambda x:-sum(np.log(sg(x[0])*L(sg(x[1]),*g)+(1-sg(x[0]))*L(0.,*g)) for g in G),[-1.,1.],method='Nelder-Mead',options=dict(maxiter=600));w,m1=sg(two.x)
print(f'steps {len(A)} sketches {len(G)} | one habit for every step m {m:.3f} loglik {-one.fun:.1f} | a share w {w:.3f} of figures with m {m1:.3f}, none in the rest, loglik {-two.fun:.1f}')
# successive steps inside a sketch: is 'beside' more common after 'beside', at equal chance?
P=[];
for _,g in A.sort_values('j').groupby('key'):
    b,p,j=g.b.values,g.p.values,g.j.values
    for i in range(1,len(g)): P.append((b[i-1],b[i],p[i],j[i]-j[i-1]))
P=np.array(P,float)
for s in (0,1):
    q=P[P[:,0]==s];r=(q[:,1].mean()-q[:,2].mean())/(1-q[:,2].mean());print('after beside' if s else 'after elsewhere','n',len(q),'beside',round(q[:,1].mean(),3),'chance',round(q[:,2].mean(),3),'m',round(r,3))
json.dump(dict(steps=len(A),sketches=len(G),m=float(m),w=float(w),m1=float(m1),gain=float(one.fun-two.fun),after={('beside' if s else 'elsewhere'):dict(n=int((P[:,0]==s).sum()),seen=float(P[P[:,0]==s,1].mean()),chance=float(P[P[:,0]==s,2].mean())) for s in (0,1)}),open('work/whose.json','w'),indent=1)
