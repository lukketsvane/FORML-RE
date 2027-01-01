"""Claim 3. How many of 100 figures would have to change form, against luck, for the law, the count and three rivals; and the log-likelihoods."""
import sys,json,time;sys.path.insert(0,'work')
from data import *
t0=time.time();B=1000
a=np.arange(0,101)/100;GM=np.array([(x,y,1-x-y) for x in a for y in a if x+y<=1+1e-9]);GM=np.clip(GM,0,1);PM=GM@B3;LOGMIX=np.log(np.maximum(PM,1e-300))
PLAW,PEQ,PFO=np.exp(LOGLAW),np.exp(LOGEQ),np.exp(LOGFORD);PC=np.exp(LC)[None];TAB=dict(law=(LOGLAW,PLAW),equation=(LOGEQ,PEQ),ford=(LOGFORD,PFO),mixture=(LOGMIX,PM),count=(LC[None],PC))
FREE=dict(law=1,equation=1,ford=1,mixture=2,count=0)
def many(N,m):
    """best grid point, its log-likelihood and the misplaced share, for many tables at once"""
    L,Q=TAB[m];S=N@L.T;i=S.argmax(1);E=np.concatenate([np.repeat(N[:,SL[k]].sum(1)[:,None],SL[k].stop-SL[k].start,1) for k in KK],1)*Q[i];return S[np.arange(len(N)),i],50*np.abs(N-E).sum(1)/N.sum(1),i
def sim(nn,p,r,B): return np.concatenate([r.multinomial(nn[i],p[SL[k]]/p[SL[k]].sum(),size=B) for i,k in enumerate(KK)],1).astype(float)
def fits(o):
    w,lw=fitw(o);e,le=fiteq(o);f,lf=fitford(o);s,lm=fitmix(o);return dict(law=(float(w[0]),float(lw[0]),flat(law(w))[0]),equation=(float(e[0]),float(le[0]),flat(equation(e))[0]),ford=(float(f[0]),float(lf[0]),flat(ford(f))[0]),mixture=(s.tolist(),lm,s@B3),count=(None,float((o*LC).sum()),PC[0]))
if __name__=='__main__':
    G=groups();r=np.random.default_rng(22);cut=sys.argv[1] if len(sys.argv)>1 else 'clear';R={}
    for n,q in G.items():
        pl,X=counts(q,cut);o=X.sum(0);nn=nk(o).astype(int);F=fits(o);d=dict(n=int(o.sum()));use=o>0;sat=float((o[use]*np.log(o[use]/expect(o,np.ones(NF))[use])).sum());d['saturated']=sat
        W=r.multinomial(len(X),np.ones(len(X))/len(X),size=B).astype(np.float32);NB=(W@X.astype(np.float32)).astype(float);LB={m:many(NB,m)[0] for m in TAB}
        for m in ('law','count','equation','ford','mixture'):
            par,ll,p=F[m];Z=sim(nn,p,r,B);l,z,_=many(Z,m);obs=off(o,p);ZS=np.where(Z>0,Z*np.log(np.maximum(Z,1)/np.concatenate([np.full(SL[k].stop-SL[k].start,max(nn[i],1)) for i,k in enumerate(KK)])),0).sum(1)
            dev=sat-ll;dz=ZS-l
            d[m]=dict(par=par,ll=ll,off=float(obs),luck=float(z.mean()),luck95=float(np.percentile(z,95)),p_off=float((1+(z>=obs).sum())/(B+1)),p_dev=float((1+(dz>=dev).sum())/(B+1)),dll=ll-F['law'][1],dll_boot=[float(x) for x in np.percentile(LB[m]-LB['law'],[2.5,97.5])],beats=float((LB[m]-FREE[m]>LB['law']-FREE['law']).mean()))
        R[n]=d;s=lambda x:x if x is None else (round(x,3) if not isinstance(x,list) else [round(v,2) for v in x])
        print(f"{n} n {d['n']}")
        for m in ('law','count','equation','ford','mixture'):
            e=d[m];print(f"   {m:9s} {str(s(e['par'])):20s} off {e['off']:5.1f} luck {e['luck']:5.1f} (95% {e['luck95']:5.1f}) p {e['p_off']:.3f} p(dev) {e['p_dev']:.3f} | logL {e['ll']:9.2f} minus law {e['dll']:+7.2f}  places [{e['dll_boot'][0]:+.1f},{e['dll_boot'][1]:+.1f}] beats law after paying for shares in {100*e['beats']:.0f}%",flush=True)
    json.dump(R,open(f'work/fit3_{cut}.json','w'),indent=1);print(round(time.time()-t0,1),'s')
