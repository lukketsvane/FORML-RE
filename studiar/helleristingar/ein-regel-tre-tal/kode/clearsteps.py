"""Steps in the sketches whose joints are all beyond doubt afterwards: do limbs still go anywhere, and beside the last?"""
import sys,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from scipy.optimize import minimize
from choice2 import design,logit
A=pd.concat([pd.read_pickle('work/o_clear0.pkl'),pd.read_pickle('work/o_clear1.pkl')]).reset_index(drop=True);print(A.shape,list(A.columns)[-4:]);sg=lambda x:1/(1+np.exp(-x));out={}
def alpha(H):
    # chance of an inner stretch when inner weigh a and limbs 1-a: n_i a/(n_i a+n_o(1-a)); only steps with an inner stretch
    ni=np.array([sum(r[1] for r in R) for R in H.R],float);no=np.array([len(R) for R in H.R])-ni;y=np.array([any(r[1] and r[4] for r in R) for R in H.R]);m=ni>0;f=lambda x:-np.log(np.where(y[m],ni[m]*x,no[m]*(1-x))/(ni[m]*x+no[m]*(1-x))).sum();g=np.linspace(.02,.98,481);return float(g[np.argmin([f(x) for x in g])]),float(y[m].mean()),float((ni[m]/(ni[m]+no[m])).mean()),int(m.sum())
L=lambda m,b,p:np.prod(np.where(b==1,m+(1-m)*p,(1-m)*(1-p)))
for n,H in (('all',A),('no joint closer than 1',A[A.clear10==1]),('no joint closer than 1.5',A[A.clear15==1])):
    a=alpha(H);K=H[H.known==1].copy();K['b']=[int(any(r[2] and r[4] for r in R)) for R in K.R];K['p']=[sum(r[2] for r in R)/len(R) for R in K.R];m=(K.b.mean()-K.p.mean())/(1-K.p.mean());X,g,y=design(K,('length','inner','beside','on'));b,ll,V=logit(X,g,y);se=np.sqrt(np.diag(V))
    out[n]=dict(steps=len(H),alpha=a[0],inner_seen=a[1],inner_chance=a[2],n_inner=a[3],known=len(K),beside=float(K.b.mean()),chance=float(K.p.mean()),m=float(m),beside_with_length=[float(b[2]),float(se[2])]);print(n,{k:(round(v,3) if isinstance(v,float) else v) for k,v in out[n].items()})
json.dump(out,open('work/clearsteps.json','w'),indent=1)
