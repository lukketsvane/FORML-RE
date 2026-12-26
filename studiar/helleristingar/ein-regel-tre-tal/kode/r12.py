"""Lewontin's way of counting: every group once (equal weight); levels place / country / world; and the best single guess."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng import *
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)];S=C[C.mclass.isin(KIND10)].reset_index(drop=True)
def equal(E,grp,name,reps=3,K=10,seed=0,B=1000):
    d=Data(E,sp,grp);rng=np.random.default_rng(seed);l0=np.zeros(d.n);l1=np.zeros(d.n)
    for r in range(reps):
        fo=folds(d.places,K,rng);N=d.table(fo,K);o,_=crossval(N,L);qg=sp.norm(o['all five mixed'][1]);tot=N.sum(0);fi=fo[d.p]
        for f in range(K):
            tr=tot-N[f];nk=tr@sp.M.T;s=(nk+3*nk.sum(0)/nk.sum());s/=s.sum(1,keepdims=True);w=s/s.sum(0);m=(w[:,sp.kof]*qg[f]).sum(0);i=fi==f;c=d.f[i];g=d.g[i];l0[i]-=np.log2(m[c])/reps;l1[i]-=np.log2(qg[f][g,c])/reps
    # sums by place and group
    n=np.zeros((d.P,d.G));A=np.zeros_like(n);D=np.zeros_like(n);np.add.at(n,(d.p,d.g),1);np.add.at(A,(d.p,d.g),l0);np.add.at(D,(d.p,d.g),l1)
    def est(W): x=W@n;a=np.nanmean(np.where(x>0,(W@A)/np.maximum(x,1),np.nan),1);b=np.nanmean(np.where(x>0,(W@D)/np.maximum(x,1),np.nan),1);return a,b
    a,b=est(np.ones((1,d.P)));u,v=est(np.random.default_rng(1).multinomial(d.P,np.full(d.P,1/d.P),size=B).astype(float))
    T=np.zeros((d.G,sp.n));np.add.at(T,(d.g,d.f),1);T=T/T.sum(1,keepdims=True)/d.G;e=lambda n:-(n[n>0]*np.log2((n/np.maximum(sp.tot(n),1e-300))[n>0])).sum()
    pl=1-sum(e(T[g]) for g in range(d.G))/e(T.sum(0));pf=plug(d);print('%-40s groups %d | every group once: before %.3f after %.3f, between groups %.1f of 100 [%.1f to %.1f]; plug-in %.1f | every figure once: plug-in %.1f'%(name,d.G,a[0],b[0],100*(1-b[0]/a[0]),*(100*np.percentile(1-v/u,[2.5,97.5])),100*pl,100*(1-pf[1]/pf[0])),round(time.time()-t0,1),flush=True)
equal(S,'mclass','ten kinds');v=C.country.value_counts();equal(C[C.country.isin(v[v>=30].index)],'country','countries with 30 clear figures or more');equal(S[S.mclass!='bronze_age_ship'],'mclass','nine kinds, no ships')
# levels, without learning: a figure and another with as many limbs from (a) the same place (b) another place of the country (c) another country
def levels(E,B=300,same_kind=False,seed=4):
    if same_kind: E=E.assign(kk=E.k.astype(str)+E.mclass)
    d=Data(E,sp,'country');cell=E.groupby(['place','k'] if not same_kind else ['place','k','mclass']).ngroup().values
    P=d.P;X=np.zeros((P,sp.n));np.add.at(X,(d.p,d.f),1);ctry=np.zeros(P,int);ctry[d.p]=d.g;M=sp.M.T;G=np.zeros((d.G,P));G[ctry,np.arange(P)]=1
    def est(w):
        wX=w[:,None]*X;Ct=G@wX;Tt=wX.sum(0);nP=X@M;nC=Ct@M;nT=Tt@M
        # for every figure with a partner at its own place and one in another place of the country
        a=((X*(X-1))@M)/np.maximum(nP-1,1);ok=nP>=2                              # sum over figures of share of partners alike
        c=((X*(Ct[ctry]-wX))@M)/np.maximum(nC[ctry]-w[:,None]*nP,1e-9);ok&=(nC[ctry]-w[:,None]*nP)>0
        t=((X*(Tt-Ct[ctry]))@M)/np.maximum(nT-nC[ctry],1e-9);W=w[:,None]*ok;n=(W*nP).sum();return (W*a).sum()/n,(W*c).sum()/n,(W*t).sum()/n,n
    r=est(np.ones(P));rng=np.random.default_rng(seed);q=np.array([est(rng.multinomial(P,np.full(P,1/P)).astype(float)) for _ in range(B)])
    f=lambda x:tuple(100*np.nanpercentile(x,[2.5,97.5]));s,c,t,n=r
    print('   same form: same place %.1f [%.1f to %.1f], other place of the country %.1f [%.1f to %.1f], other country %.1f [%.1f to %.1f] | figures counted %d'%(100*s,*f(q[:,0]),100*c,*f(q[:,1]),100*t,*f(q[:,2]),n))
    print('   of the unlikeness: inside places %.1f [%.1f to %.1f], between places of a country %.1f [%.1f to %.1f], between countries %.1f [%.1f to %.1f]'%(100*(1-s)/(1-t),*f((1-q[:,0])/(1-q[:,2])),100*(s-c)/(1-t),*f((q[:,0]-q[:,1])/(1-q[:,2])),100*(c-t)/(1-t),*f((q[:,1]-q[:,2])/(1-q[:,2]))))
print('levels, all clear');levels(C);print('levels, ten kinds');levels(S)
# the best single guess, by kind and number of limbs
g=S.groupby(['mclass','k','t']).size().reset_index(name='n');g['row']=[t==int(np.argmax(PAIRS[k]==2)) for k,t in zip(g.k,g.t)];tot=g.groupby(['mclass','k']).n.sum();best=g.sort_values(['n','row']).groupby(['mclass','k']).tail(1).set_index(['mclass','k'])
z=best.assign(tot=tot);z['share']=z.n/z.tot;bad=z[(~z.row)&(z.tot>=5)];print('cells with 5 figures or more:',int((z.tot>=5).sum()),'| cells where the commonest form is not the row:',len(bad));print(bad[['n','tot']].to_string() if len(bad) else '')
r=g[g.row].set_index(['mclass','k']).n.reindex(tot.index).fillna(0);print('row share by kind and k (n):');print((r/tot).unstack().round(2).to_string());print(tot.unstack().fillna(0).astype(int).to_string())
