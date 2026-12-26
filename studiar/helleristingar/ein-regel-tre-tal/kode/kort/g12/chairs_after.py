"""After the ninth round, seen afterwards: (a) how large a change can the new chairs rule out, (b) the clear chairs of both sets, (c) the number of limbs before and since 1925, museum by museum, with limits and with the years dealt out by lot inside each museum."""
import re,sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
t=open('FORML-RE/traktat/ressurssider/stolen-i-profil.html',encoding='utf8').read();rec={}
for m in re.finditer(r'\[(-?\d{3,4}|null),"(M[^"]*)","(https?://[^"]*)","((?:[^"\\]|\\.)*)",([^\]]*)\]',t):
    y,p,u,n,_=m.groups();i=re.search(r'(NMK\.[\d.]+\w*|O\d+|OK-[\w.-]+)',u);rec[i.group(1) if i else u]=(None if y=='null' else int(y),n)
C=pd.read_parquet('work/o_chairs_open.parquet').rename(columns={'cub_t33':'cub','c1.0':'c1'});C['year']=[rec.get(str(i),(None,))[0] for i in C.id];C['k']=C.k_t33;C['museum']=np.where(C.id.astype(str).str.startswith('O'),'vam','nmk');C['set']=1
N=pd.read_pickle('work/chairs9.pkl');N['year']=N.y0;N['set']=2;D=pd.concat([C,N],ignore_index=True)[['set','museum','id','year','k','cub','c1']];D['new']=D.year>=1925;D['clear']=D.c1==D.cub
c=D[D.k.between(6,12)].copy();c['k']=c.k.astype(int);c['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(c.k,c['cub'])];rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};V=lambda q:vec(q.rename(columns={'cub':'cub_t33','k':'k_t33'}));w=lambda q:float(W[best(V(q))])
def res(q,B=4000,s=3): H=np.array([V(q.iloc[[i]]) for i in range(len(q))]);r=np.random.default_rng(s);R=r.multinomial(len(H),np.ones(len(H))/len(H),size=B)@H;return W[np.argmax(R@LT.T,1)]
def tell(n,q): s=q[q.k==6];print(f'{n:34s} {len(q):4d} rows {(q.pairs==2).sum():4d} for {sum((q.k==k).sum()*rowp[k] for k in K):6.1f}  w {w(q):5.2f} {np.percentile(res(q),[2.5,97.5]).round(2)}  six {(s.pairs==2).sum()} of {len(s)}')
print('(a)');dated=c[c.year.notna()]
for s in (1,2): a,b=dated[(dated.set==s)&~dated.new],dated[(dated.set==s)&dated.new];r=res(a,s=3)/res(b,s=4);print('set',s,'before over since',round(w(a)/w(b),2),'limits',np.percentile(r,[2.5,97.5]).round(2),'as large as 1.9 in',round(100*(r>=1.93).mean(),1),'of 100')
a,b=dated[~dated.new],dated[dated.new];tell('both sets before',a);tell('both sets since',b);r=res(a,s=3)/res(b,s=4);print('both: ratio',round(w(a)/w(b),2),np.percentile(r,[2.5,97.5]).round(2))
tell('new set, all',c[c.set==2]);tell('first set, all',c[c.set==1]);tell('both, all',c)
print('(b)');q=c[c.clear];tell('clear first',q[q.set==1]);tell('clear new',q[q.set==2]);tell('clear both',q);tell('clear both before',q[q.year.notna()&~q.new]);tell('clear both since',q[q.year.notna()&q.new])
print('(c)');rng=np.random.default_rng(7);E=D[D.year.notna()].copy();E['two']=E.k==2;E['mid']=E.k.isin([4,5])
for s in (1,2):
    q=E[E.set==s];a,b=q[~q.new],q[q.new]
    for v in ('two','mid'): x,y=a[v].mean(),b[v].mean();lo=[np.percentile(rng.binomial(len(z),z[v].mean(),4000)/len(z)*100,[2.5,97.5]).round(1) for z in (a,b)];print('set',s,v,f'before {100*x:.1f} {lo[0]} of {len(a)}, since {100*y:.1f} {lo[1]} of {len(b)}')
    obs=sum(((z.new)&z.two).sum() for _,z in q.groupby('museum'));hit=0;G=[(z.new.values,z.two.values) for _,z in q.groupby('museum') if z.new.any() and (~z.new).any()];o=sum((n&t).sum() for n,t in G);S=[sum((rng.permutation(n)&t).sum() for n,t in G) for _ in range(4000)];print('   inside museums: two-limbed since',o,'years dealt by lot',round(np.mean(S),1),'at most',max(S))
print('mean limbs',E.groupby(['set','new']).k.mean().round(2).to_dict());z=E.copy();z['p']=pd.cut(z.year,[0,1700,1750,1800,1850,1900,1925,1950,1975,2030],right=False);print(z.groupby('p').two.agg(['size','mean']).assign(mean=lambda x:(100*x['mean']).round(0)).T.to_string())
N2=N[(N.k==2)&N.new];print(N2.groupby('title').size().sort_values(ascending=False).head(40).to_string())
