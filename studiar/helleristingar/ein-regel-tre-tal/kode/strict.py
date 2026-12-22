"""From strokes to stones, twice: all steps against all carvings, and steps with no joint in doubt against carvings with no joint in doubt."""
import sys,json;sys.path.insert(0,'work')
from rows import *
sg=lambda x:1/(1+np.exp(-x));Lk=lambda m,b,p:np.prod(np.where(b==1,m+(1-m)*p,(1-m)*(1-p)))
def habit(A):
    A=A[A.known==1].copy();A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];A['p']=[sum(r[2] for r in R)/len(R) for R in A.R];G=[(g.b.values,g.p.values) for _,g in A.groupby('key')]
    best=min((minimize(lambda x:-sum(np.log(sg(x[0])*Lk(sg(x[1]),*g)+(1-sg(x[0]))*Lk(0.,*g)) for g in G),s,method='Nelder-Mead',options=dict(maxiter=600)) for s in ([-1.,1.],[1.,0.],[0.,2.])),key=lambda r:r.fun);return len(A),len(G),*sg(best.x)
A=pd.concat([pd.read_pickle('work/o_clear0.pkl'),pd.read_pickle('work/o_clear1.pkl')]).reset_index(drop=True);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];o={}
for n,H,C in (('all',A,E),('no joint in doubt 1.0',A[A.clear10==1],E[E['c1.0']==E.cub_t33]),('no joint in doubt 1.5',A[A.clear15==1],E[E['c1.5']==E.cub_t33])):
    s,g,w,m=habit(H);O=tab(C);P=two(w,m);o[n]=dict(steps=s,sketches=g,w=float(w),m1=float(m),carvings=len(C),law=explained(O,LAW),from_strokes=explained(O,P),halves=[explained(tab(C[C.half==h]),P) for h in (0,1)],misplaced=misplaced(O,P),misplaced_law=misplaced(O,LAW));print(n,{k:(np.round(v,3).tolist() if not isinstance(v,int) else v) for k,v in o[n].items()})
# interval for the prediction from resampled sketches
rng=np.random.default_rng(2);H=A[A.known==1];K=H.key.unique();ix=H.groupby('key').indices;O=tab(E);x=[]
for _ in range(40): q=np.concatenate([ix[k] for k in rng.choice(K,len(K))]);B=H.iloc[q].copy();B['key']=np.repeat(np.arange(len(K)),[1]*len(K)) if False else np.concatenate([[j]*len(ix[k]) for j,k in enumerate(rng.choice(K,len(K)))])[:len(B)] if False else B.key;s,g,w,m=habit(B);x.append((w,m,explained(O,two(w,m))))
x=np.array(x);o['interval']=dict(w=np.percentile(x[:,0],[2.5,97.5]).tolist(),m1=np.percentile(x[:,1],[2.5,97.5]).tolist(),from_strokes=np.percentile(x[:,2],[2.5,97.5]).tolist());print(o['interval']);json.dump(o,open('work/strict.json','w'),indent=1)
