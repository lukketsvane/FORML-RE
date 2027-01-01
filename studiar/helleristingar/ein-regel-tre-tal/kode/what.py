"""The third number: are limbs that follow each other round the outline alike? Same measure for carvings and controls."""
import sys,pickle,os;sys.path.insert(0,'work')
from base import *;from limbs import rows,COL;from like import pairs
def order(L,f,B=0,rng=None):
    """neighbours against the same limbs in any order: per figure, correlation of neighbours round the outline plus 1/(n-1). 0: order carries nothing"""
    v=L[f].to_numpy(float);i=L.i.to_numpy();s=np.flatnonzero(np.r_[True,i[1:]!=i[:-1]]);n=np.diff(np.r_[s,len(i)]);o=[]
    for m in np.unique(n):
        X=v[s[n==m][:,None]+np.arange(m)];X=X-X.mean(1,keepdims=True);d=(X**2).sum(1);ok=d>1e-9;I=(X[ok]*np.roll(X[ok],-1,1)).sum(1)/d[ok];J=(X[ok]*np.roll(X[ok],-2,1)).sum(1)/d[ok];o.append(np.c_[np.full(ok.sum(),m),I+1/(m-1),J+1/(m-1),i[s[n==m]][ok]])
    return np.vstack(o)
def prep(L,k):
    L=L.sort_values(['i','pos']).reset_index(drop=True);L['k']=L.i.map(k);n=L.groupby('i').size();L=L[(L.i.map(n)==L.k)&L.k.between(6,20)].reset_index(drop=True);L['lp']=np.log(L.p);L['lb']=np.log(L.b);L['ab']=np.log(L.p/L.b);return L
def control(w,sel=None):
    R=pickle.load(open(f'work/o_{w}.pkl','rb'));T=pd.read_parquet(f'work/o_{w}.parquet');o=[];k={}
    for j,r in enumerate(R):
        if r['share']<.8 or (sel is not None and not sel(r)): continue
        k[j]=r['m'][.033]['k'];o+=rows(r,j)
    return prep(pd.DataFrame(o,columns=COL),k)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.half==0)].set_index('i');L=pd.read_parquet('work/L.parquet');L=prep(L[L.i.isin(E.index)],E.k_t33);fam=L.i.map(E.family)
    def rep(n,L):
        o=order(L,'lp');b=order(L,'lb');print(f'{n:26s} figures {len(o):6d} length: next {o[:,1].mean():.3f} (se {o[:,1].std()/len(o)**.5:.3f}) next but one {o[:,2].mean():.3f} | breadth: next {b[:,1].mean():.3f} next but one {b[:,2].mean():.3f}')
    rep('carved, all',L)
    for f in ('animal','human','vessel','symbol'): rep('carved '+f,L[fam==f].reset_index(drop=True))
    rep('real organisms',control('organisms'));rep('real mammals',control('organisms',lambda r:'mammal' in r['set']));rep('random blobs',control('random'))
    if os.path.exists('work/o_sketch.pkl'): rep('modern sketches',control('sketch'))
