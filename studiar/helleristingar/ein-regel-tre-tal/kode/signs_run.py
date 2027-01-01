"""Fifth registration. Signs drawn by designers: hieroglyphs, game icons and interface icons, never read before the seal."""
import sys,json;sys.path.insert(0,'work')
from signs import *
from base import *
SEALED=('hiero','games','mdi')
def result(q,B=400,seed=5):
    q=q[(q.share>=.8)&q.k_t33.between(6,12)].reset_index(drop=True);O=tab(q);pairs=forms(6,True)[int(np.argmin(LAW[6]))];s=q[q.k_t33==6];rng=np.random.default_rng(seed);a=[];x=[];t=[]
    for _ in range(B):
        b=q.iloc[rng.integers(len(q),size=len(q))];o=tab(b);a.append(fit_alpha(o));z=b[b.k_t33==6];t.append((z.cub_t33==pairs).mean())
    c=lambda v:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
    return dict(n=int(len(q)),by_limbs={int(k):int(v) for k,v in q.k_t33.value_counts().sort_index().items()},alpha=float(fit_alpha(O)),alpha_ci=c(a),count=float(explained(O,LAW)),ends=float(explained(O,grow(1e-6,12))),rows=float(fit1(lambda w:loglik(O,ROWS(w)),0.,.98,50)),misplaced=float(misplaced(O,LAW)),six=int(len(s)),three_pairs=int((s.cub_t33==pairs).sum()),three_pairs_share=float((s.cub_t33==pairs).mean()),three_pairs_ci=c(t))
def ROWS(w):
    from openjoints3 import rows
    return rows(w)
if __name__=='__main__':
    names=SEALED if sys.argv[1]=='open' else tuple(sys.argv[1].split(','));T=[]
    for s in names:
        f=f'work/s_{s}.parquet'
        if not os.path.exists(f): table(s).to_parquet(f)
        T.append(pd.read_parquet(f))
    A=pd.concat(T,ignore_index=True);R=dict(all=result(A),**{s:result(A[A.set==s]) for s in names if ((A.set==s)&(A.share>=.8)&A.k_t33.between(6,12)).sum()>=30});R['read']={s:int((A.set==s).sum()) for s in names};json.dump(R,open('work/fifth.json' if sys.argv[1]=='open' else 'work/fifth_open.json','w'),indent=1);print(json.dumps(R,indent=1))
