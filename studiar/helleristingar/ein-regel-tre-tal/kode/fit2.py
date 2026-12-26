"""Claim 2. One weight for all numbers of limbs, against one weight for each number. Null: simulated, figure by figure and with places that differ."""
import sys,json,time;sys.path.insert(0,'work')
from data import *
from scipy.optimize import minimize
P=np.exp(LOGLAW);CUM=np.cumsum(P,1);t0=time.time()
def lr(N):
    N=np.atleast_2d(N);tot=0.;S=0.
    for k in KK:
        L=N[:,SL[k]]@LOGLAW[:,SL[k]].T;tot=tot+L;S=S+peak(L,LG)[1]
    return 2*(S-peak(tot,LG)[1])
def random_effects(X):
    """places differ: ln w of a place is normal with mean mu and spread tau"""
    L=X@LOGLAW.T;h=LG[1]-LG[0]
    def f(p):
        mu,tau=p[0],np.exp(p[1]);q=-.5*((LG-mu)/tau)**2;q-=np.logaddexp.reduce(q);A=L+q;m=A.max(1);return -(m+np.log(np.exp(A-m[:,None]).sum(1))).sum()
    w,v=fitw(X.sum(0));best=(v[0],float(np.log(w[0])),0.)
    for t in (-1.5,-.5,.3):
        z=minimize(f,[np.log(w[0]),t],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-3,maxiter=160))
        if -z.fun>best[0]+1e-6: best=(-z.fun,float(z.x[0]),float(np.exp(z.x[1])))
    return best,v[0]
def draw(X,mu,tau,r,B):
    """simulated tables with the same numbers of figures in every place and number of limbs"""
    J,K=[],[]
    for i,k in enumerate(KK):
        n=X[:,SL[k]].sum(1).astype(int);J.append(np.repeat(np.arange(len(X)),n));K.append(np.full(n.sum(),i))
    J=np.concatenate(J);K=np.concatenate(K);out=np.zeros((B,NF))
    for b in range(B):
        g=np.clip(np.rint((r.normal(mu,tau,len(X))-LG[0])/(LG[1]-LG[0])).astype(int),0,len(LG)-1)[J];u=K+r.random(len(J))
        c=(CUM[g]<u[:,None]).sum(1);np.add.at(out[b],np.clip(c,0,NF-1),1)
    return out
if __name__=='__main__':
    G=groups();r=np.random.default_rng(21);R={};cut=sys.argv[1] if len(sys.argv)>1 else 'clear';BI,BC=2000,int(sys.argv[2]) if len(sys.argv)>2 else 300
    for n,q in G.items():
        if n=='all rock' and cut=='clear' and False: continue
        pl,X=counts(q,cut);o=X.sum(0);w=fitw(o)[0][0];nn=nk(o).astype(int);x=float(lr(o)[0]);p=flat(law(w))[0]
        N=np.concatenate([r.multinomial(nn[i],p[SL[k]]/p[SL[k]].sum(),size=BI) for i,k in enumerate(KK)],1);z=lr(N);pi=(1+(z>=x).sum())/(BI+1)
        wk=[];ck=[]
        for i,k in enumerate(KK):
            if nn[i]==0: wk.append(None);ck.append(None);continue
            L=o[SL[k]]@LOGLAW[:,SL[k]].T;a,v=peak(L,LG);ok=LG[L>=v[0]-1.9207];wk.append(float(np.exp(a[0])));ck.append((float(np.exp(ok.min())),float(np.exp(ok.max()))))
        d=dict(n=int(o.sum()),w=float(w),lr=x,free=int((nn>0).sum()-1),null_mean=float(z.mean()),null95=float(np.percentile(z,95)),p_figures=float(pi),wk=wk,ck=ck,nk=nn.tolist())
        if X.sum(1).max()>1 and len(pl)>5:
            (lm,mu,tau),l0=random_effects(X);z=lr(draw(X,mu,tau,r,BC));pc=(1+(z>=x).sum())/(BC+1);d.update(mu=float(np.exp(mu)),tau=tau,gain=float(lm-l0),p_places=float(pc),null_mean_places=float(z.mean()),null95_places=float(np.percentile(z,95)))
        R[n]=d;f=lambda v:'  -  ' if v is None else ('<.001' if v<.001 else '>999' if v>999 else f'{v:.3g}')
        print(f"{n:23s} n {d['n']:5d} w {w:.3f} | LR {x:6.2f} on {d['free']} | luck, figures alone: mean {d['null_mean']:.1f}, 95% {d['null95']:.1f}, p {pi:.4f}"+(f" | places differ (spread of ln w {d['tau']:.2f}, gain {d['gain']:.1f}): mean {d['null_mean_places']:.1f}, 95% {d['null95_places']:.1f}, p {d['p_places']:.4f}" if 'tau' in d else ''),flush=True)
        print('      w by k: '+'  '.join(f"{k}:{f(a)} [{f(b[0])}-{f(b[1])}]" if b else f"{k}: -" for k,a,b in zip(KK,wk,ck)),flush=True)
    json.dump(R,open(f'work/fit2_{cut}.json','w'),indent=1);print(round(time.time()-t0,1),'s')
