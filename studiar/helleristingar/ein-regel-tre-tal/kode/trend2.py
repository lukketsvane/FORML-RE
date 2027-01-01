"""Claim 2, sharper: one slope b, w(k) = w8 (k/8)^b, tested against b = 0 with the null simulated, figure by figure and with places that differ. Then the same slope in the known drawings."""
import sys,json,time;sys.path.insert(0,'work')
from fit2 import *
st=5;SG=LG[::st];SLOG=LOGLAW[::st];h=SG[1]-SG[0];BG=np.round(np.arange(-6,6.01,.15),2);MID=int(np.argmin(np.abs(BG)));JX=np.arange(len(SG))
IDX={(j,k):np.clip(np.rint(JX+b*np.log(k/8)/h).astype(int),0,len(SG)-1) for j,b in enumerate(BG) for k in KK}
def slope(N):
    N=np.atleast_2d(N).astype(np.float32);P={k:N[:,SL[k]]@SLOG[:,SL[k]].T.astype(np.float32) for k in KK};V=np.empty((len(N),len(BG)));W=np.empty_like(V)
    for j in range(len(BG)):
        S=sum(P[k][:,IDX[j,k]] for k in KK);a=S.argmax(1);V[:,j]=S[np.arange(len(N)),a];W[:,j]=SG[a]
    j=V.argmax(1);r=np.arange(len(N));return BG[j],np.exp(W[r,j]),2*(V[r,j]-V[:,MID]),V
if __name__=='__main__':
    t0=time.time();G=groups();r=np.random.default_rng(27);R={};cut=sys.argv[1]
    for n,q in G.items():
        X=counts(q,cut)[1];o=X.sum(0);nn=nk(o).astype(int)
        if o.sum()<30: continue
        b,w8,g,V=slope(o);ok=BG[V[0]>=V[0].max()-1.9207];W=r.multinomial(len(X),np.ones(len(X))/len(X),size=400).astype(np.float32);bb=slope(W@X.astype(np.float32))[0];w=fitw(o)[0][0];p=flat(law(w))[0]
        z=slope(np.concatenate([r.multinomial(nn[i],p[SL[k]]/p[SL[k]].sum(),size=1000) for i,k in enumerate(KK)],1))[2];d=dict(b=float(b[0]),g=float(g[0]),place=[float(x) for x in np.percentile(bb,[2.5,97.5])],p_figures=float((1+(z>=g[0]).sum())/1001));s=''
        if X.sum(1).max()>1:
            (lm,mu,tau),_=random_effects(X)
            if tau>0: z=slope(draw(X,mu,tau,r,200))[2];d['p_places']=float((1+(z>=g[0]).sum())/201);s=f"p if places differ {d['p_places']:.3f}"
        R[n]=d;print(f"{n:22s} {cut} n {int(o.sum()):5d} b {b[0]:+.2f} by place [{d['place'][0]:+.2f},{d['place'][1]:+.2f}] likelihood [{ok.min():+.2f},{ok.max():+.2f}] LR {g[0]:.2f} p {d['p_figures']:.3f} {s} | w at 6 {w8[0]*(6/8)**b[0]:.2f}, at 12 {w8[0]*1.5**b[0]:.2f}, factor {2**b[0]:.2f} [{2**d['place'][0]:.2f}-{2**d['place'][1]:.2f}]",flush=True)
    json.dump(R,open(f'work/trend2_{cut}.json','w'),indent=1);print(round(time.time()-t0,1),'s')
