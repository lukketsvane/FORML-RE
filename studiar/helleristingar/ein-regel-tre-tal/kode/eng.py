"""Held-out questions saved. Everything works on tables of counts: fold x group x form."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(v,'1')
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import numpy as np,pandas as pd,pickle
from math import factorial
HERE='work/'
_P=pickle.load(open(HERE+'qforms.pkl','rb'));F=_P['F'];PAIRS=_P['pairs'];T=_P['T']
KIND10=['anthropomorph','geometric','quadruped_other','caprid','bronze_age_ship','deer','sun_wheel','stupa','weapon','hunter_warrior']
class Space:
    """all forms with lo..hi limbs in one row"""
    def __init__(s,lo,hi):
        s.lo,s.hi=lo,hi;s.ks=list(range(lo,hi+1));s.off={};n=0
        for k in s.ks: s.off[k]=n;n+=len(F[k])
        s.n=n;s.kof=np.concatenate([np.full(len(F[k]),k-lo) for k in s.ks]);s.nk=len(s.ks)
        s.M=np.zeros((s.nk,n));s.M[s.kof,np.arange(n)]=1   # sums over forms with the same number of limbs
        s.pairs=np.concatenate([PAIRS[k] for k in s.ks]).astype(float)
        s.count=s.law(1.);l=-np.log(s.count)
        def z(x):
            m=(s.count*x)@s.M.T;v=(s.count*(x-m[s.kof])**2)@s.M.T;return (x-m[s.kof])/np.sqrt(np.maximum(v[s.kof],1e-12))*(v[s.kof]>1e-9)
        s.row=(s.pairs==2).astype(float)
        s.feat=np.stack([z(s.pairs),z(l),z(s.row)],1)
    def law(s,w):
        """next limb anywhere, a place that makes a new pair counts as w places"""
        P=np.ones(1);o={k:np.ones(1) for k in (2,3,4)}
        for k in range(4,s.hi):
            S,O=T[k];A=w*S+O;P=P@(A/A.sum(1,keepdims=True));o[k+1]=P
        return np.concatenate([o[k] for k in s.ks])
    def ford(s,al):
        """Ford: inner stretches count al, limbs 1-al (0: only limbs split; .5: the count)"""
        P=np.ones(1);o={k:np.ones(1) for k in (2,3,4)}
        import trees
        for k in range(4,s.hi):
            I,L=ford_step(k);A=al*I+(1-al)*L;P=P@(A/A.sum(1,keepdims=True));o[k+1]=P
        return np.concatenate([o[k] for k in s.ks])
    def norm(s,p):
        """make each number of limbs sum to one; p (...,forms)"""
        return p/np.maximum((p@s.M.T)[...,s.kof],1e-300)
    def tot(s,n): return (n@s.M.T)[...,s.kof]
_ford={}
def ford_step(k):
    if k not in _ford:
        from trees import moves
        ix={c:i for i,c in enumerate(F[k+1])};I=np.zeros((len(F[k]),len(ix)));L=np.zeros_like(I)
        for i,c in enumerate(F[k]):
            for a,t,n in moves(c):
                if a=='edge': (I if t==0 else L)[i,ix[n]]+=1
        _ford[k]=(I,L)
    return _ford[k]
WG=np.exp(np.linspace(np.log(.02),np.log(6),58))
class Learn:
    """ways to learn the shares. Every function takes counts (...,forms) and gives shares that sum to one within each number of limbs"""
    def __init__(s,sp):
        s.sp=sp;s.LW=np.log(np.maximum(np.stack([sp.law(w) for w in WG]),1e-300));s.lw=np.log(WG)
        s.R=np.stack([sp.count,sp.norm(sp.row+1e-9),sp.ford(1e-6),sp.norm(np.ones(sp.n)),sp.law(6.)])   # count, all in a row, only limbs split, all forms alike, pairs liked
        s.R=np.maximum(s.R,1e-6);s.R=sp.norm(s.R)
    def w_ml(s,n,l0=None,sd=None):
        L=n@s.LW.T
        if l0 is not None: L=L-(s.lw-np.asarray(l0)[...,None])**2/(2*sd*sd)
        i=np.argmax(L,-1);return s.lw[i]
    def onelaw(s,lw):
        x=np.clip(np.interp(np.ravel(lw),s.lw,np.arange(len(s.lw))),0,len(s.lw)-1);i=np.floor(x).astype(int);j=np.minimum(i+1,len(s.lw)-1);f=(x-i)[:,None]
        P=(1-f)*np.exp(s.LW[i])+f*np.exp(s.LW[j]);return P.reshape(np.shape(lw)+(s.sp.n,))
    def smooth(s,n,prior,b): return (n+b*prior)/(s.sp.tot(n)+b)
    def em(s,n,pi0,m,it=60):
        """shares of the simple rules; m figures' worth of prior"""
        pi=np.broadcast_to(pi0,n.shape[:-1]+(len(s.R),)).copy()
        for _ in range(it):
            q=pi@s.R;g=(n/np.maximum(q,1e-300))@s.R.T*pi;pi=(g+m*pi0);pi/=np.maximum(pi.sum(-1,keepdims=True),1e-300)
        return pi
    def tilt(s,n,q0,lam,it=7):
        """q0 * exp(theta . features), ridge lam; n (B,forms), q0 (B,forms) or (forms)"""
        X=s.sp.feat;B=n.shape[0];J=X.shape[1];th=np.zeros((B,J));N=n@s.sp.M.T;lq=np.log(np.maximum(np.broadcast_to(q0,n.shape),1e-300));nF=n@X;XX=np.einsum('fi,fj->fij',X,X).reshape(len(X),-1);lam=np.broadcast_to(np.asarray(lam,float),(B,))
        for _ in range(it):
            p=lq+th@X.T;p=s.sp.norm(np.exp(p-p.max(-1,keepdims=True)));c=N[:,s.sp.kof]*p
            Ek=np.stack([(p*X[:,j])@s.sp.M.T for j in range(J)],-1)          # B,k,J
            g=nF-np.einsum('bk,bkj->bj',N,Ek)-lam[:,None]*th
            H=(c@XX).reshape(B,J,J)-np.einsum('bk,bki,bkj->bij',N,Ek,Ek)+lam[:,None,None]*np.eye(J)+1e-9*np.eye(J)
            st=np.linalg.solve(H,g[...,None])[...,0];th=th+np.clip(st,-1.5,1.5)
        p=lq+th@X.T;return s.sp.norm(np.exp(p-p.max(-1,keepdims=True)))
GA=np.array([3,10,30,100,300.]);GB=np.array([1,3,8,20,50,120,300,1000.]);GS=np.array([.05,.1,.2,.4,.8,1.6]);GM=np.array([1,4,15,50,200,1000.]);GL=np.array([.5,2,6,20,60,200,1000.])
def crossval(N,L,weights=None):
    """N: fold x group x forms (counts). Gives, for every fold, shares without the group (base) and with it, for several ways to learn.
    All smoothing is chosen inside the nine other folds."""
    K,Gn,n=N.shape;sp=L.sp;tot=N.sum(0);o={m:(np.zeros((K,n)),np.zeros((K,Gn,n))) for m in ('counts','one number','rules','tilt','tilt+counts')};hyper=[]
    for f in range(K):
        tr=tot-N[f];inner=[g for g in range(K) if g!=f];Itr=np.stack([tr-N[g] for g in inner]);Ite=np.stack([N[g] for g in inner])   # 9 x G x forms
        lt=lambda P:(Ite*np.log(np.maximum(P,1e-300))).sum((1,2))
        p0=tr.sum(0);ip0=Itr.sum(1);ite0=Ite.sum(1)
        # one number, no group
        lw0=L.w_ml(p0);ilw0=L.w_ml(ip0);P0=L.onelaw(lw0);iP0=L.onelaw(ilw0)
        a=GA[np.argmax([(ite0*np.log(L.smooth(ip0,iP0,a))).sum() for a in GA])]
        q0=L.smooth(p0,P0,a);iq0=L.smooth(ip0,iP0,a)
        # counts
        b=GB[np.argmax([lt(L.smooth(Itr,iq0[:,None],b)).sum() for b in GB])];qc=L.smooth(tr,q0,b)
        o['counts'][0][f]=q0;o['counts'][1][f]=qc
        # one number per group
        sd=GS[np.argmax([lt(L.onelaw(L.w_ml(Itr,ilw0[:,None]*np.ones((1,Gn)),x))).sum() for x in GS])]
        lwg=L.w_ml(tr,lw0*np.ones(Gn),sd);o['one number'][0][f]=P0;o['one number'][1][f]=L.onelaw(lwg)
        # simple rules mixed
        u=np.full(len(L.R),1/len(L.R));pi0=L.em(p0,u,1.);ipi0=L.em(ip0,u,1.)
        m=GM[np.argmax([lt(L.em(Itr,ipi0[:,None],x,25)@L.R).sum() for x in GM])];pg=L.em(tr,pi0,m)
        o['rules'][0][f]=pi0@L.R;o['rules'][1][f]=pg@L.R
        # tilt of the common shares
        J=len(inner);fl=Itr.reshape(J*Gn,n);fq=np.repeat(iq0,Gn,0)
        QT=[L.tilt(fl,fq,x).reshape(J,Gn,n) for x in GL];i=int(np.argmax([lt(Q).sum() for Q in QT]));lam=GL[i];qt=L.tilt(tr,q0,lam)
        o['tilt'][0][f]=q0;o['tilt'][1][f]=qt
        b2=GB[np.argmax([lt(L.smooth(Itr,QT[i],b)).sum() for b in GB])];o['tilt+counts'][0][f]=q0;o['tilt+counts'][1][f]=L.smooth(tr,qt,b2)
        hyper.append((a,b,sd,m,lam,b2,float(np.exp(lw0))))
    names=list(o);o['all five mixed']=(np.mean([o[m][0] for m in names],0),np.mean([o[m][1] for m in names],0))
    return o,np.array(hyper)
def folds(places,K,rng):
    """places are dealt to K folds by lot"""
    u=len(places);x=np.arange(u)%K;rng.shuffle(x);return x
class Data:
    def __init__(s,E,sp,group):
        E=E[E.k.between(sp.lo,sp.hi)];g=E[group] if isinstance(group,str) else E[group[0]].astype(str)+'~'+E[group[1]].astype(str)
        s.E=E;s.g,s.names=pd.factorize(g);s.p,s.places=pd.factorize(E.place);s.f=E.t.values+np.array([sp.off[k] for k in range(sp.lo,sp.hi+1)])[E.k.values-sp.lo]
        s.n=len(E);s.G=len(s.names);s.P=len(s.places);s.sp=sp
    def table(s,fold,K,w=None):
        N=np.zeros((K,s.G,s.sp.n));np.add.at(N,(fold[s.p],s.g,s.f),1. if w is None else w);return N
def run(d,L,reps=3,K=10,seed=0):
    """mean over deals of places to folds: questions per figure without and with the group, one line per figure"""
    rng=np.random.default_rng(seed);acc={};H=[]
    for r in range(reps):
        fo=folds(d.places,K,rng);N=d.table(fo,K);o,h=crossval(N,L);H.append(h)
        for m,(q0,qg) in o.items():
            l0=-np.log2(np.maximum(q0[fo[d.p],d.f],1e-300));l1=-np.log2(np.maximum(qg[fo[d.p],d.g,d.f],1e-300))
            a=acc.setdefault(m,[np.zeros(d.n),np.zeros(d.n)]);a[0]+=l0/reps;a[1]+=l1/reps
    return acc,np.concatenate(H)
def sumby(p,P,x): return np.bincount(p,x,P)
def boot(d,l0,l1,B=2000,seed=1):
    """resample whole places: questions per figure before, after, saved, share saved"""
    rng=np.random.default_rng(seed);n=np.bincount(d.p,minlength=d.P).astype(float);a,b=sumby(d.p,d.P,l0),sumby(d.p,d.P,l1)
    W=rng.multinomial(d.P,np.full(d.P,1/d.P),size=B).astype(float);nn,A,C=W@n,W@a,W@b
    q=lambda x:np.percentile(x,[2.5,97.5]);h0,h1=l0.mean(),l1.mean()
    return dict(n=d.n,places=d.P,groups=d.G,h0=h0,h1=h1,saved=h0-h1,share=1-h1/h0,saved_ci=q((A-C)/nn),share_ci=q(1-C/A),h0_ci=q(A/nn))
def line(name,r): return '%-34s n %5d places %4d groups %3d | before %.3f after %.3f | saved per 100 figures %5.1f [%5.1f to %5.1f] | of 100 questions %5.1f [%5.1f to %5.1f]'%(name,r['n'],r['places'],r['groups'],r['h0'],r['h1'],100*r['saved'],100*r['saved_ci'][0],100*r['saved_ci'][1],100*r['share'],100*r['share_ci'][0],100*r['share_ci'][1])
def plug(d,mm=False):
    """plug-in: shares taken from the very figures they are tried on"""
    sp=d.sp;N=np.zeros((d.G,sp.n));np.add.at(N,(d.g,d.f),1)
    def H(n):
        t=sp.tot(n);m=n>0;h=-(n[m]*np.log2(n[m]/t[m])).sum()
        if mm: h+=((m@sp.M.T).astype(float)-(n@sp.M.T>0)).sum()/2/np.log(2)
        return h
    a=H(N.sum(0))/d.n;b=sum(H(N[g]) for g in range(d.G))/d.n;return a,b
def load(): return pd.read_parquet(HERE+'U.parquet')
if __name__=='__main__':
    sp=Space(6,12);from core import law as lw
    print('count law equals k!/(|Aut|(2k-5)!!):',max(abs(sp.count[sp.kof==k-6]-lw(k,cubic=True)).max() for k in range(6,13)),'forms',sp.n)
    print('w=1 vs Ford .5',abs(sp.count-sp.ford(.5)).max());print('row chance',{k:round(float(sp.count[(sp.kof==k-6)&(sp.row>0)][0]),3) for k in range(6,13)})
