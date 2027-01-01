"""A wider family that holds the law and Ford's rule as lines: a lone limb weighs w, a limb in a pair v, a body stretch 1. Law: v=1. Ford: v=w. Only pairs matter: v."""
import sys,json,time;sys.path.insert(0,'work')
from data import *
t0=time.time()
def two(w,v,hi=12):
    P={4:np.ones((len(w),1))}
    for k in range(4,hi):
        S=step(k);Q=P[k]/(w[:,None]*S['lone'].sum(1)+v[:,None]*S['pair'].sum(1)+S['body'].sum(1));P[k+1]=(Q*w[:,None])@S['lone']+(Q*v[:,None])@S['pair']+Q@S['body']
    return P
g=np.linspace(np.log(.002),np.log(500),101);A,B=[x.ravel() for x in np.meshgrid(g,g,indexing='ij')];LT=np.log(np.maximum(flat(two(np.exp(A),np.exp(B))),1e-300)).astype(np.float32)
if __name__=='__main__':
    G=groups();r=np.random.default_rng(28);tot={}
    for cut in ('clear','strict'):
        for n,q in G.items():
            X=counts(q,cut)[1];o=X.sum(0)
            if o.sum()<20: continue
            L=(LT@o.astype(np.float32)).reshape(101,101).astype(float);i=np.unravel_index(L.argmax(),L.shape);ll=L.max();lw=fitw(o)[1][0];lf=fitford(o)[1][0];le=fiteq(o)[1][0];pair=L[50 if False else np.argmin(np.abs(g))].max()
            pv=L.max(0);ok=np.exp(g[pv>=ll-1.9207]);pw=L.max(1);okw=np.exp(g[pw>=ll-1.9207]);W=r.multinomial(len(X),np.ones(len(X))/len(X),size=200).astype(np.float32);N=W@X.astype(np.float32);bb=[(np.exp(A[j]),np.exp(B[j])) for j in (N@LT.T).argmax(1)];bb=np.array(bb);q2=np.percentile(bb,[2.5,97.5],axis=0)
            print(f"{n:22s} {cut:6s} n {int(o.sum()):5d} | w {np.exp(g[i[0]]):7.3f} [{q2[0,0]:.3f}-{q2[1,0]:.3f}] v {np.exp(g[i[1]]):7.3f} [{q2[0,1]:.3f}-{q2[1,1]:.3f}] | logL over law {ll-lw:.2f} over Ford {ll-lf:.2f} over equation {ll-le:.2f} | only v (w=1) minus law {pair-lw:+.2f}",flush=True)
    print(round(time.time()-t0,1),'s')
