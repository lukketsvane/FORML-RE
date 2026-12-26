"""Every number that is new in the mended text and was not worked out before. Arguments: which parts."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
Q=pd.read_pickle('v11/Q.pkl');man=['anthropomorph','hunter_warrior'];rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K}
P=Q[Q.mclass.isin(man)];p=sys.argv[1:]
w=lambda q:float(W[best(vec(q))])
if 'paint' in p:
    q=Q[(Q.technique=='painting')&(Q.k==6)];b=q[q.region.astype(str).str.contains('Brandberg')|q.site.astype(str).str.contains('Brandberg')]
    print('painted six',len(q),'rows',(q.pairs==2).sum(),'Brandberg',len(b),round(len(b)/len(q),3));o=q[~q.id.isin(b.id)];print('others by country',o.country.value_counts().to_dict(),o.country.nunique(),'without NA',o[o.country!='NA'].country.nunique())
    q=Q[(Q.technique=='painting')&Q.k.between(6,8)];b=q[q.region.astype(str).str.contains('Brandberg')|q.site.astype(str).str.contains('Brandberg')];print('892?',len(q),len(b),round(len(b)/len(q),3))
if 'asia' in p:
    rng=np.random.default_rng(4)
    def wrong(n,r): return sum(abs(int(r[k])-round(n[k]*rowp[k])) for k in n)
    for c in ['Africa','Asia','Europe','Australia','Oceania']:
        q=P[P.continent==c]
        if not len(q): continue
        n={k:int((q.k==k).sum()) for k in K};r={k:int(((q.k==k)&(q.pairs==2)).sum()) for k in K};s=np.array([wrong(n,{k:rng.binomial(n[k],rowp[k]) for k in n}) for _ in range(4000)]);print(c,len(q),'wrong side',wrong(n,r),'usual',round(s.mean(),1),'median',np.median(s),'chance',round((s>=wrong(n,r)).mean(),4))
    n={k:int((P.k==k).sum()) for k in K};r={k:int(((P.k==k)&(P.pairs==2)).sum()) for k in K};s=np.array([wrong(n,{k:rng.binomial(n[k],rowp[k]) for k in n}) for _ in range(20000)]);print('all',len(P),wrong(n,r),'usual',round(s.mean(),1),np.median(s),'chance',round((s>=wrong(n,r)).mean(),4))
if 'ships' in p:
    q=Q[Q.mclass=='bronze_age_ship'];V=vec(q);print(len(q),'w',w(q))
    def LLw(t): return sum(float((V[SL[k]]*np.log(np.maximum(np.asarray(t[k]),1e-300))).sum()) for k in K)
    gw=[(LLw(grow(x)),x) for x in np.linspace(.05,.2,61)];print('one number: best',max(gw))
    row={k:(PAIR[k]==2).astype(float) for k in K}
    gm=[(sum(float((V[SL[k]]*np.log(np.maximum(m*row[k]+(1-m)*np.asarray(LAW[k]),1e-300))).sum()) for k in K),m) for m in np.linspace(.5,.98,97)];print('some want the row: best',max(gm))
if 'fits' in p:
    # the growth rule against the rule on finished forms, by likelihood
    from weight import LAW as L
    def beta(V):
        o=[]
        for b in np.linspace(-4,6,401):
            s=0
            for k in K: z=np.asarray(L[k])*np.exp(-b*PAIR[k]);z=z/z.sum();s+=float((V[SL[k]]*np.log(z)).sum())
            o.append((s,b))
        return max(o)
    def growth(V): return max((sum(float((V[SL[k]]*np.log(np.maximum(np.asarray(t[k]),1e-300))).sum()) for k in K),x) for x,t in T)
    T=[(x,grow(x)) for x in np.exp(np.linspace(np.log(.04),np.log(20),120))]
    kinds={'ships':Q[Q.mclass=='bronze_age_ship'],'goats':Q[Q.mclass=='caprid'],'quad':Q[Q.mclass=='quadruped_other'],'paint':Q[Q.technique=='painting'],'people':P,'all':Q}
    for n,q in kinds.items(): V=vec(q);a,b=growth(V),beta(V);print(f'{n:8s} {len(q):5d} growth w {a[1]:.2f} ll {a[0]:.1f} | finished beta {b[1]:.2f} e^-b {np.exp(-b[1]):.2f} ll {b[0]:.1f} | difference {a[0]-b[0]:.1f}')
if 'books' in p:
    f=pd.read_pickle('g12/fair.pkl');print('fair',len(f),'books',f.source.nunique(),'places',f.by.nunique(),'w',w(f))
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);m=E.mclass.str.replace(' ?','',regex=False);C=E[m.isin(man)&(E['c1.0']==E.cub_t33)]
    def lim(q,by,B=600):
        r=np.random.default_rng(1);H=np.array([vec(z) for _,z in q.groupby(by)]);b=[W[best(r.multinomial(len(H),np.ones(len(H))/len(H))@H)] for _ in range(B)];return len(H),np.percentile(b,[2.5,97.5]).round(2)
    print('names stand',len(P),w(P),lim(P,'source'));print('not Namibia',(P.country!='NA').sum(),lim(P[P.country!='NA'],'source'));print('all clear',len(C),w(C),lim(C,'source'))
    out=C[~C.id.isin(P.id)];print('taken away',len(out),round(w(out),2))
if 'breadth' in p:
    A=Q[Q.mclass.isin(['caprid','quadruped_other'])].copy();print('columns with breadth',[c for c in A.columns if c in ('br','ink','rough')])
    for nm,q in (('goats and others',A),('goats',A[A.mclass=='caprid']),('others',A[A.mclass=='quadruped_other']),('people',P)):
        t=pd.qcut(q.br,3,labels=['thin','middle','stout']);print(nm,{l:(len(q[t==l]),round(w(q[t==l]),2)) for l in ['thin','middle','stout']})
