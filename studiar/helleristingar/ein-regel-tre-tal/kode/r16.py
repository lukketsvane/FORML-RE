"""The ladder of questions, from knowing nothing to knowing kind and country. And sketches: what the sketch shows."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng2 import *
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)];S=C[C.mclass.isin(KIND10)].reset_index(drop=True);IX={k:{c:i for i,c in enumerate(F[k])} for k in F}
uni=sp.norm(np.ones(sp.n))
def ladder(E,name,cols):
    out=[]
    d=None
    for c in cols:
        d,o=run2(E,sp,L,c,2);out.append(('+ '+' and '.join(c),o['tilt+counts'][1]));base=o['tilt+counts'][0]
    # one number learnt elsewhere
    rng=np.random.default_rng(0);one=np.zeros(d.n)
    for r in range(2):
        fo=folds(d.places,10,rng);N=d.table(fo,10).sum(1);tot=N.sum(0)
        for f in range(10): i=fo[d.p]==f;one[i]-=np.log2(L.onelaw(L.w_ml(tot-N[f]))[d.f[i]])/2
    rows=[('all forms alike',-np.log2(uni[d.f])),('the count',-np.log2(sp.count[d.f])),('one number, learnt elsewhere',one),('shares, learnt elsewhere',base)]+out
    W=np.random.default_rng(1).multinomial(d.P,np.full(d.P,1/d.P),size=2000).astype(float);n=W@np.bincount(d.p,minlength=d.P);u=rows[0][1]
    print('##',name,'n',d.n,'places',d.P);s=lambda z:W@sumby(d.p,d.P,z)
    for m,x in rows: print('   %-34s questions per 100 figures %.1f [%.1f to %.1f] | of all questions with nothing known, saved %.1f of 100 [%.1f to %.1f]'%(m,100*x.mean(),*(100*np.percentile(s(x)/n,[2.5,97.5])),100*(1-x.mean()/u.mean()),*(100*np.percentile(1-s(x)/s(u),[2.5,97.5]))))
    print('  t',round(time.time()-t0,1),flush=True)
ladder(S,'ten kinds',[['mclass'],['country'],['mclass','country']]);ladder(C,'all clear',[['country']]);ladder(S[S.k>=8],'ten kinds, 8 to 12',[['mclass'],['mclass','country']])
Q=pd.read_parquet('work/o_sketch_open.parquet');Q=Q[(Q.share>=.8)&(Q['c1.0']==Q.cub_t33)&Q.k_t33.between(6,12)].copy();Q['k']=Q.k_t33;Q['t']=[IX[a][b] for a,b in zip(Q.k_t33,Q.cub_t33)];Q['place']=Q.key.astype(str);Q['kind']=Q.set.astype(str)
print('sketches clear 6-12',len(Q),'things',Q.kind.nunique(),Q.kind.value_counts().head(12).to_dict(),'median',Q.kind.value_counts().median())
v=Q.kind.value_counts();
for least in (10,30):
    q=Q[Q.kind.isin(v[v>=least].index)]
    if len(q)<200: continue
    d=Data(q,sp,'kind');o,_=run(d,L,1);p=plug(d)
    for m in ('tilt+counts','all five mixed'): print('sketches, things with %d or more: '%least+line(m,boot(d,*o[m],B=1000)),'plug-in %.1f'%(100*(1-p[1]/p[0])),round(time.time()-t0,1),flush=True)
