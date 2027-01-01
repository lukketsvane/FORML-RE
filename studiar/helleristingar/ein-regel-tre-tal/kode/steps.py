"""Sketches stroke by stroke: where did each new limb land, and does that agree with what the finished forms say?"""
import sys,pickle;sys.path.insert(0,'work')
from base import *;from scipy.optimize import minimize_scalar
def p_inner(k,a): return a*(k-3)/(a*(k-3)+(1-a)*k)
def fit(k,y): return minimize_scalar(lambda a:-np.log(np.where(y,p_inner(k,a),1-p_inner(k,a))).sum(),bounds=(.001,.999),method='bounded').x
if __name__=='__main__':
    rng=np.random.default_rng(2);H=pd.DataFrame(pickle.load(open('work/o_history.pkl','rb')),columns=['s','word','j','n','k','limb','len']);print(len(H),H.s.nunique());h=H[H.k>=4]
    for k,g in h.groupby('k'): print(k,len(g),'on inner %.3f'%(1-g.limb.mean()),'counting law %.3f'%p_inner(k,.5))
    a=fit(h.k.to_numpy(float),(h.limb==0).to_numpy());G=h.groupby('s').indices;K=list(G);b=[]
    for _ in range(300): i=np.concatenate([G[K[j]] for j in rng.integers(len(K),size=len(K))]);q=h.iloc[i];b.append(fit(q.k.to_numpy(float),(q.limb==0).to_numpy()))
    print('alpha from steps %.3f (%.3f to %.3f) steps %d'%(a,*np.percentile(b,[2.5,97.5]),len(h)))
    S=pd.read_parquet('work/o_sketch.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});S=S[(S.share>=.98)&(S.k_t33>=5)];print('alpha from the finished forms',round(fit_alpha(tab(S)),3),len(S));w=set(H.word);
    lo=h[h.j<=h.n/2];hi=h[h.j>h.n/2];print('first half of the strokes',round(fit(lo.k.to_numpy(float),(lo.limb==0).to_numpy()),3),len(lo),'second half',round(fit(hi.k.to_numpy(float),(hi.limb==0).to_numpy()),3),len(hi))
    A=set(pd.read_parquet('work/o_fresh0.parquet').set);q=h[h.word.isin(A)];print('animals',round(fit(q.k.to_numpy(float),(q.limb==0).to_numpy()),3),len(q))
