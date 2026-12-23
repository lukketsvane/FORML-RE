"""Claim 2: the same saving from both sides, held out."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng import *
from sklearn.linear_model import LogisticRegression
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)]
def both(E,grp,name,reps=2,K=10,seed=0,logit=True):
    d=Data(E,sp,grp);rng=np.random.default_rng(seed);k=d.E.k.values-6;z=lambda:np.zeros(d.n);R={n:z() for n in ('T0dir','T0','T1','g0','g1','g1c','g1l','hit0','hit1','hg0','hg1')}
    X=np.concatenate([np.eye(sp.nk)[sp.kof],sp.feat],1)
    for r in range(reps):
        fo=folds(d.places,K,rng);N=d.table(fo,K);o,_=crossval(N,L);q0,qg=o['tilt+counts'];qg=sp.norm(qg);tot=N.sum(0);fi=fo[d.p]
        for f in range(K):
            i=fi==f;tr=tot-N[f];nk=tr@sp.M.T;inner=[g for g in range(K) if g!=f]          # kinds x k
            sm=lambda n,b:(n+b*((n.sum(1,keepdims=True)+.5)/(n.sum()+.5*d.G)))/(n.sum(0)+b)
            BB=[3,10,30,100,300.];b=BB[int(np.argmax([sum(((N[g]@sp.M.T)*np.log(sm(nk-N[g]@sp.M.T,b))).sum() for g in inner) for b in BB]))];pk=sm(nk,b)       # share of kinds given number of limbs
            J=pk[:,sp.kof]*qg[f];mix=J.sum(0);post=J/mix;c=d.f[i];g=d.g[i]
            R['T0dir'][i]-=np.log2(q0[f][c])/reps;R['T0'][i]-=np.log2(mix[c])/reps;R['T1'][i]-=np.log2(qg[f][g,c])/reps
            R['g0'][i]-=np.log2(pk[g,sp.kof[c]])/reps;R['g1'][i]-=np.log2(post[g,c])/reps
            s2=lambda n,p,b:(n+b*p[:,sp.kof])/(n.sum(0)+b);BC=[3,10,30,100,300,1000.]
            b2=BC[int(np.argmax([sum((N[h]*np.log(s2(tr-N[h],sm(nk-N[h]@sp.M.T,b),x))).sum() for h in inner) for x in BC]))];pc=s2(tr,pk,b2);R['g1c'][i]-=np.log2(pc[g,c])/reps
            if logit:
                gg,cc=np.nonzero(tr);m=LogisticRegression(C=.05,max_iter=300).fit(X[cc],gg,sample_weight=tr[gg,cc]);P=np.full((d.G,sp.n),1e-6);P[m.classes_]=np.maximum(m.predict_proba(X).T,1e-6);P/=P.sum(0);R['g1l'][i]-=np.log2(P[g,c])/reps
            # one best guess each
            best0=np.array([np.where(sp.kof==j)[0][np.argmax(q0[f][sp.kof==j])] for j in range(sp.nk)]);bestg=np.array([[np.where(sp.kof==j)[0][np.argmax(qg[f][a][sp.kof==j])] for j in range(sp.nk)] for a in range(d.G)])
            R['hit0'][i]+=(best0[sp.kof[c]]==c)/reps;R['hit1'][i]+=(bestg[g,sp.kof[c]]==c)/reps;R['hg0'][i]+=(pk.argmax(0)[sp.kof[c]]==g)/reps;R['hg1'][i]+=(post.argmax(0)[c]==g)/reps
    print('##',name);print(line('form, told the kind: own table',boot(d,R['T0dir'],R['T1'])));print(line('form, told the kind: one joint table',boot(d,R['T0'],R['T1'])));print(line('kind, told the form: one joint table',boot(d,R['g0'],R['g1'])))
    print(line('kind, told the form: own counts',boot(d,R['g0'],R['g1c'])))
    if logit: print(line('kind, told the form: own regression',boot(d,R['g0'],R['g1l'])))
    print('   largest difference between the two sides for any one figure, joint table: %.1e'%np.abs((R['T0']-R['T1'])-(R['g0']-R['g1'])).max())
    W=np.random.default_rng(1).multinomial(d.P,np.full(d.P,1/d.P),size=1000).astype(float);n=W@np.bincount(d.p,minlength=d.P);ci=lambda x:tuple(100*np.percentile((W@sumby(d.p,d.P,x))/n,[2.5,97.5]))
    print('   one guess, right of 100: form %.1f, told the kind %.1f, gain %.1f [%.1f to %.1f] | kind %.1f, told the form %.1f, gain %.1f [%.1f to %.1f]'%(100*R['hit0'].mean(),100*R['hit1'].mean(),100*(R['hit1']-R['hit0']).mean(),*ci(R['hit1']-R['hit0']),100*R['hg0'].mean(),100*R['hg1'].mean(),100*(R['hg1']-R['hg0']).mean(),*ci(R['hg1']-R['hg0'])))
    # plug-in identity
    T=np.zeros((d.G,sp.n));np.add.at(T,(d.g,d.f),1);H=lambda n,ax:0
    ent=lambda n:-(n[n>0]*np.log2(n[n>0]/n.sum())).sum()
    hT=sum(ent(T.sum(0)[sp.kof==j]) for j in range(7));hTg=sum(ent(T[a][sp.kof==j]) for a in range(d.G) for j in range(7) if T[a][sp.kof==j].sum()>0);nk=T@sp.M.T;hg=sum(ent(nk[:,j]) for j in range(7));hgT=sum(ent(T[:,c]) for c in range(sp.n) if T[:,c].sum()>0)
    print('   plug-in: form %.4f - %.4f = %.4f ; kind %.4f - %.4f = %.4f ; shares %.1f and %.1f of 100'%(hT/d.n,hTg/d.n,(hT-hTg)/d.n,hg/d.n,hgT/d.n,(hg-hgT)/d.n,100*(1-hTg/hT),100*(1-hgT/hg)));print('  t',round(time.time()-t0,1),flush=True)
S=C[C.mclass.isin(KIND10)]
both(S,'mclass','kind, ten kinds');both(C,'country','country, all clear',logit=False);both(S[S.mclass!='bronze_age_ship'],'mclass','kind, no ships',logit=False)
