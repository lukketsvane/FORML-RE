"""For every kind of figure, the mixtures of the three rules that its clear figures do not contradict: the likelihood region at 95 per cent, widened by the design effect of whole sites (or words)."""
import sys,json;sys.path.insert(0,'work')
from triangle import *
ST=.01;GR=np.array([(e,1-e-g,g) for e in np.arange(0,1+1e-9,ST) for g in np.arange(0,1-e+1e-9,ST)]).clip(0,1)
def ll(O,S): return sum((O[k]*np.log(np.maximum(S@B3[k],1e-300))).sum(1) for k in KK)
def deff(q,by,B=150):
    """variance of the fitted position (rows minus ends) when sites are resampled, over the same when figures are"""
    if not by: return 1.
    v=[]
    for g in (list(q.groupby(by).indices.values()),[np.array([i]) for i in range(len(q))]):
        r=np.random.default_rng(8);v.append(np.var([(lambda s:s[2]-s[0])(best(tab(q.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])]))[0]) for _ in range(B)]))
    return max(1.,float(v[0]/v[1]))
def one(n,q,by):
    q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].reset_index(drop=True)
    if len(q)<20: return n,None
    O=tab(q);L=ll(O,GR);s,top=best(O);d=deff(q,by);x=2*(top-L)/d;I=GR[x<=5.99];M=GR[x<=3.84];return n,dict(n=len(q),share=s.tolist(),deff=d,lo=M.min(0).tolist(),hi=M.max(0).tolist(),region=np.round(I,2).tolist(),count_out=float(2*(top-ll(O,np.array([[0,1.,0]]))[0])/d))
if __name__=='__main__':
    R=dict(x for x in Parallel(4)(delayed(one)(*j) for j in jobs()) if x[1]);json.dump(R,open('work/region.json','w'))
    f=lambda r,i:f"{100*r['share'][i]:3.0f} [{100*r['lo'][i]:.0f}-{100*r['hi'][i]:.0f}]"
    for n,r in R.items(): print(f"{n:14s} n {r['n']:5d} design effect {r['deff']:.2f}  ends {f(r,0):14s} anywhere {f(r,1):15s} again {f(r,2):14s} the count is off by {r['count_out']:.1f} (5.99 is the limit)")
