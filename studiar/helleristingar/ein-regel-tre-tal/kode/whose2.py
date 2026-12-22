import sys;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from scipy.optimize import minimize
sg=lambda x:1/(1+np.exp(-x));L=lambda m,b,p:np.prod(np.where(b==1,m+(1-m)*p,(1-m)*(1-p)))
for n,f in (('drawings 1-60','work/o_choice.pkl'),('drawings 61-120','work/o_new_steps.pkl')):
    A=pd.read_pickle(f);A=A[A.known==1].copy();A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];A['p']=[sum(r[2] for r in R)/len(R) for R in A.R];G=[(g.b.values,g.p.values) for _,g in A.groupby('key')]
    one=minimize(lambda x:-sum(np.log(L(sg(x[0]),*g)) for g in G),[-1.],method='Nelder-Mead');two=minimize(lambda x:-sum(np.log(sg(x[0])*L(sg(x[1]),*g)+(1-sg(x[0]))*L(0.,*g)) for g in G),[-1.,1.],method='Nelder-Mead',options=dict(maxiter=600));P=[]
    for _,g in A.sort_values('j').groupby('key'):
        b,p=g.b.values,g.p.values;P+=[(b[i-1],b[i],p[i]) for i in range(1,len(g))]
    P=np.array(P,float);m=[(P[P[:,0]==s,1].mean()-P[P[:,0]==s,2].mean())/(1-P[P[:,0]==s,2].mean()) for s in (0,1)]
    print(n,'steps',len(A),'sketches',len(G),'m',round(sg(one.x[0]),3),'| w, m1',sg(two.x).round(3),'gain',round(one.fun-two.fun,1),'| m after elsewhere, after beside',np.round(m,3),'n',[(P[:,0]==s).sum() for s in (0,1)])
# by word: which things are drawn by repeating?
A=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);A=A[A.known==1].copy();A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];A['p']=[sum(r[2] for r in R)/len(R) for R in A.R]
w=A.groupby('word').agg(n=('b','size'),b=('b','mean'),p=('p','mean'));w['m']=(w.b-w.p)/(1-w.p);w=w[w.n>=25].sort_values('m');print(w.round(2).to_string())
