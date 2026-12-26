"""The fairest crowd of people: every clear person in the books whose names do not follow the outline, as the catalogue has it, checked by nobody's eye. What it weighs, and whether it could stand first in the paper."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
from scipy.stats import chi2
CUT=set(json.load(open('work/named.json')));D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);E['pairs']=[int(PAIR[k][IX[k][c]]) for c,k in zip(E.cub_t33,E.k)];E['by']=E.source.astype(str)+'|'+E.site.astype(str);E['cl']=E['c1.0']==E.cub_t33;m=E.mclass.str.replace(' ?','',regex=False);man=['anthropomorph','hunter_warrior'];fair=~E.source.astype(str).isin(CUT)
Q=pd.read_pickle('v11/Q.pkl');P=Q[Q.mclass.isin(man)]
F=E[m.isin(man)&E.cl&fair];print('in 34 books',len(CUT),'| fair people',len(F),'places',F.by.nunique(),'countries',F.country.nunique(),'books',F.source.nunique())
def w(q): return round(float(W[best(vec(q))]),2)
def bs(q,by='by',B=300):
    X=vec(q);r=np.random.default_rng(1);H=np.array([vec(z) for _,z in q.groupby(by)]);b=[W[best(r.multinomial(len(H),np.ones(len(H))/len(H))@H)] for _ in range(B)];return w(q),*(round(float(v),2) for v in np.percentile(b,[2.5,97.5]))
rowp=lambda k:LAW[k][PAIR[k]==2].sum()
def line(q):
    o=0
    for k in K: z=q[q.k==k];n=len(z);r=(z.pairs==2).sum();o+=abs(int(r)-int(round(n*rowp(k))))
    return o
def told(q):
    rng=np.random.default_rng(2);n={k:(q.k==k).sum() for k in K};s=[sum(abs(rng.binomial(n[k],rowp(k))-round(n[k]*rowp(k))) for k in K) for _ in range(3000)];return line(q),round(np.mean(s),1),round(float((np.array(s)>=line(q)).mean()),3)
def eight(q):
    x=0;o=[]
    for k in (6,7,8): n=vec(q)[SL[k]];e=n.sum()*np.asarray(LAW[k]);x+=((n-e)**2/e).sum();o+=[(int(a),round(float(b),1)) for a,b in zip(n,e)]
    return o,round(x,2),round(float(chi2.sf(x,5)),3)
def show(n,q): print(f'\n{n}: {len(q)}, places {q.by.nunique()}, rows {(q.pairs==2).sum()} for {sum((q.k==k).sum()*rowp(k) for k in K):.1f}, w by place {bs(q)}, by book {bs(q,"source")}\n   wrong side, by luck, chance {told(q)}\n   by limbs {({k:(int((q[q.k==k].pairs==2).sum()),int((q.k==k).sum()),round(float((q.k==k).sum()*rowp(k)),1)) for k in K})}\n   eight forms {eight(q)}\n   8 to 12, forks: found {q[q.k>=8].pairs.value_counts().sort_index().to_dict()} count { {j:round(float(sum((q.k==k).sum()*LAW[k][PAIR[k]==j].sum() for k in range(8,13))),1) for j in (2,3,4,5,6)} } w {bs(q[q.k>=8])}')
show('fair people',F);show('off Namibia',F[F.country!='NA']);show('Namibia',F[F.country=='NA']);show('painted',F[F.technique=='painting']);show('cut',F[F.technique!='painting'])
show('fair and the name stands',F[F.id.isin(P.id)]);show('the 751',P)
O=E[(m=='quadruped_other')&E.cl&fair];show('other four-legged, fair books',O);G=E[(m=='caprid')&E.cl&fair];show('goats, fair books',G)
print(F.country.value_counts().to_dict());print(F.source.value_counts().head(12).to_dict());print('of them not standing',(~F.id.isin(P.id)).sum(),F.mclass.value_counts().to_dict())
F.to_pickle('g12/fair.pkl')
