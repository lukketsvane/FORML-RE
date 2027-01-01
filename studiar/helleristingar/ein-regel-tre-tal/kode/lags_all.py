"""Beside which earlier limb does a new one land? Every drawing, with intervals from resampled drawings; and what follows on what."""
import sys,json;sys.path.insert(0,'work')
from lag import *;from strict_test import known
H=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);H=H[H.k>=4].reset_index(drop=True);G=list(H.groupby('key').indices.values());rng=np.random.default_rng(6);f=lambda q:(lambda t:(t.beside/t.chance).to_numpy())(lags(q));t=lags(H);p=f(H);b=np.array([f(H.iloc[np.concatenate([G[i] for i in rng.integers(len(G),size=len(G))])].reset_index(drop=True)) for _ in range(300)]);lo,hi=np.percentile(b,[2.5,97.5],0);out={'by lag':[dict(ago=i+1,n=int(t.n[i]),times=float(p[i]),lo=float(lo[i]),hi=float(hi[i])) for i in range(len(p))]}
K=known(pd.concat([pd.read_pickle(f'work/o_clear{i}.pkl') for i in (0,1,2)]).reset_index(drop=True)).sort_values('j');S=[]
for n,(_,g) in enumerate(K.groupby('key')): x,c=g.b.values,g.p.values;S+=[(x[i-1],x[i],c[i],n) for i in range(1,len(g))]
S=np.array(S,float);ids=np.unique(S[:,3]);R={i:S[S[:,3]==i] for i in ids}
def after(S): return [S[S[:,0]==s,1].mean() for s in (0,1)]
b=np.array([after(np.vstack([R[i] for i in rng.choice(ids,len(ids))])) for _ in range(300)]);lo,hi=np.percentile(b,[2.5,97.5],0);out['after']={k:dict(n=int((S[:,0]==s).sum()),seen=float(S[S[:,0]==s,1].mean()),chance=float(S[S[:,0]==s,2].mean()),lo=float(lo[s]),hi=float(hi[s])) for s,k in ((0,'elsewhere'),(1,'beside'))}
print(json.dumps(out));json.dump(out,open('work/lags_all.json','w'),indent=1)
