"""Several things told at once: the pulls of kind, country ... are added; the finest cells are then smoothed towards that."""
import sys;sys.path.insert(0,'work')
from eng import *
def stats(sp,X,n,lq,off):
    p=lq+off@X.T;p=sp.norm(np.exp(p-p.max(-1,keepdims=True)));N=n@sp.M.T;J=X.shape[1];c=N[:,sp.kof]*p
    Ek=np.stack([(p*X[:,j])@sp.M.T for j in range(J)],-1);g=n@X-np.einsum('bk,bkj->bj',N,Ek)
    XX=np.einsum('fi,fj->fij',X,X).reshape(len(X),-1);H=(c@XX).reshape(-1,J,J)-np.einsum('bk,bki,bkj->bij',N,Ek,Ek);return p,g,H
def add_tilt(L,n,q0,facs,lams,cyc=5):
    """n: cells x forms; facs: list of group index per cell; lams: ridge per factor"""
    sp=L.sp;X=sp.feat;J=X.shape[1];lq=np.log(np.maximum(np.broadcast_to(q0,n.shape),1e-300));th=[np.zeros((int(f.max())+1,J)) for f in facs]
    for c in range(cyc):
        for i,f in enumerate(facs):
            off=sum(t[g] for t,g in zip(th,facs));p,g,H=stats(sp,X,n,lq,off);G=np.zeros_like(th[i]);HH=np.zeros((len(G),J,J));np.add.at(G,f,g);np.add.at(HH,f,H)
            G-=lams[i]*th[i];HH+=lams[i]*np.eye(J);th[i]=th[i]+np.clip(np.linalg.solve(HH,G[...,None])[...,0],-1.5,1.5)
    off=sum(t[g] for t,g in zip(th,facs));p=lq+off@X.T;return sp.norm(np.exp(p-p.max(-1,keepdims=True)))
def add_counts(L,n,q0,facs,bs,ga):
    sp=L.sp;l=np.log(q0)*np.ones((len(n),1))
    for f,b in zip(facs,bs):
        m=np.zeros((int(f.max())+1,sp.n));np.add.at(m,f,n);l=l+ga*(np.log(L.smooth(m,q0,b))[f]-np.log(q0))
    return sp.norm(np.exp(l-l.max(-1,keepdims=True)))
def crossval2(N,L,facs):
    """N: fold x cell x forms"""
    K,Cn,n=N.shape;sp=L.sp;tot=N.sum(0);nf=len(facs);o={m:(np.zeros((K,n)),np.zeros((K,Cn,n))) for m in ('counts','tilt','tilt+counts')}
    LG=[(10.,)*nf,(20.,)*nf,(60.,)*nf,(200.,)*nf];CG=[(20.,1.),(50.,1.),(120.,1.),(50.,.7),(120.,.7)]
    for f in range(K):
        tr=tot-N[f];inner=[g for g in range(K) if g!=f];lt=lambda P,g:float((N[g]*np.log(np.maximum(P,1e-300))).sum())
        p0=tr.sum(0);P0=L.onelaw(L.w_ml(p0));iq=[];
        for g in inner: x=tr-N[g];y=x.sum(0);iq.append(L.smooth(y,L.onelaw(L.w_ml(y)),30.))
        q0=L.smooth(p0,P0,30.)
        S=np.zeros(len(LG));C=np.zeros(len(CG));QT=[[None]*len(inner) for _ in LG];QC=[[None]*len(inner) for _ in CG]
        for j,g in enumerate(inner[::2]):
            x=tr-N[g]
            for i,l in enumerate(LG): QT[i][j]=add_tilt(L,x,iq[2*j],facs,l,3);S[i]+=lt(QT[i][j],g)
            for i,(b,ga) in enumerate(CG): QC[i][j]=add_counts(L,x,iq[2*j],facs,(b,)*nf,ga);C[i]+=lt(QC[i][j],g)
        i=int(S.argmax());c=int(C.argmax());B=GB[2:]
        b1=B[np.argmax([sum(lt(L.smooth(tr-N[g],QT[i][j],b),g) for j,g in enumerate(inner[::2])) for b in B])]
        b2=B[np.argmax([sum(lt(L.smooth(tr-N[g],QC[c][j],b),g) for j,g in enumerate(inner[::2])) for b in B])]
        qt=add_tilt(L,tr,q0,facs,LG[i],5);qc=add_counts(L,tr,q0,facs,(CG[c][0],)*nf,CG[c][1])
        for m,q in (('tilt',qt),('tilt+counts',L.smooth(tr,qt,b1)),('counts',L.smooth(tr,qc,b2))): o[m][0][f]=q0;o[m][1][f]=q
    nm=list(o);o['all mixed']=(np.mean([o[m][0] for m in nm],0),np.mean([o[m][1] for m in nm],0));return o
def run2(E,sp,L,cols,reps=2,seed=0,K=10):
    E=E[E.k.between(sp.lo,sp.hi)].reset_index(drop=True);E['cell']=E[cols].astype(str).agg('~'.join,axis=1);d=Data(E,sp,'cell');facs=[]
    first=d.E.reset_index(drop=True).groupby(d.g).head(1);first=first.set_index(pd.Index(d.g[first.index])).sort_index()
    for c in cols: facs.append(pd.factorize(first[c].astype(str))[0])
    rng=np.random.default_rng(seed);acc={}
    for r in range(reps):
        fo=folds(d.places,K,rng);o=crossval2(d.table(fo,K),L,facs)
        for m,(q0,qg) in o.items():
            a=acc.setdefault(m,[np.zeros(d.n),np.zeros(d.n)]);a[0]-=np.log2(q0[fo[d.p],d.f])/reps;a[1]-=np.log2(qg[fo[d.p],d.g,d.f])/reps
    return d,acc
if __name__=='__main__':
    import time;t0=time.time();sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)];S=C[C.mclass.isin(KIND10)]
    for cols in (['mclass'],['country'],['technique'],['continent'],['mclass','country'],['mclass','country','technique']):
        d,o=run2(S,sp,L,cols);print('##',' + '.join(cols),'| ten kinds')
        for m,(a,b) in o.items(): print(line(m,boot(d,a,b)),flush=True)
        print('  t',round(time.time()-t0,1),flush=True)
