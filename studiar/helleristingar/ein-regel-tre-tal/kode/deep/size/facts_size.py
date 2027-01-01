"""The numbers of the text, from half 0, whole rocks and plates drawn again 1000 times."""
import sys;sys.path.insert(0,'deep/size')
from sizes import *
d=table(0);d.to_parquet('deep/size/t0.parquet');d=d[np.isfinite(d.mb)&(d.mb>0)&d.kind.isin(['person','goat','beast','ship'])&(d.k>=2)].copy();d['gk']=d.g+'|'+d.kind;d['ms']=d.L/d.mb;d['S']=d[['W','Hh']].min(axis=1);d['one']=1
rng=np.random.default_rng(0)
def boot(q,y,x='L'):
    Z=np.log(q[[x,y]].where(q[[x,y]]>0)).dropna();q=q.loc[Z.index];G=q.gk;n=G.groupby(G).transform('size');Z=(Z-Z.groupby(G).transform('mean'))[n>1];r=q.rock[n>1];a=np.c_[Z[y]*Z[x],Z[x]**2];A=pd.DataFrame(a).groupby(r.values).sum().values;B=[(lambda s:s[0]/s[1])(A[rng.integers(len(A),size=len(A))].sum(0)) for _ in range(1000)];return f'{A[:,0].sum()/A[:,1].sum():.2f} [{np.percentile(B,2.5):.2f},{np.percentile(B,97.5):.2f}] n{len(Z)} rocks{len(A)}'
s=d[d.solid&(d.k>=3)]
for nm,q0 in (('solid',s),('all',d[d.k>=3]),('solid books',s[~s.nordic]),('solid nordic',s[s.nordic])):
    for k in (None,'person','goat','beast','ship'):
        q=q0 if k is None else q0[q0.kind==k]
        if len(q)<30: continue
        print(nm,k or 'four kinds','| breadth',boot(q,'mb'),'| limb breadth',boot(q,'wl'),'| short side',boot(q,'S'),'| limbs',boot(q,'k'))
print('technique');
for t,q in s[~s.nordic].groupby('technique'):
    if len(q)>200: print(t,boot(q,'mb'),boot(q,'wl'),boot(q,'S'))
o=[]
def raw(q,y='mb'):
    Z=np.log(q[['L',y]]);G=q.gk;n=G.groupby(G).transform('size');Z=(Z-Z.groupby(G).transform('mean'))[n>1];return len(Z),(Z[y]*Z.L).sum()/(Z.L**2).sum()
for b,q in s.groupby('source'):
    n,e=raw(q)
    if n>=50: o.append((b,n,e))
o=pd.DataFrame(o,columns=['b','n','e']);print(len(o),'sources, below 1:',(o.e<1).sum(),'above 0:',(o.e>0).sum(),o.sort_values('e').round(2).to_string(header=False,index=False))
q=s[s.ms.between(10,13)];print('limbs at 10-13 breadths',q.groupby('kind').k.agg(['mean','size']).round(2).to_dict())
u=s.assign(b=pd.cut(s.ms,[0,6,9,12,16,22,200]));print(u.pivot_table(index='b',columns='kind',values='k',aggfunc='mean').round(1))
print('how much of the limbs: kind alone, L/b alone')
y=np.log(s.k);X=np.log(s.ms);f=lambda M:1-((y-M@np.linalg.lstsq(M,y,rcond=None)[0])**2).sum()/((y-y.mean())**2).sum();K=pd.get_dummies(s.kind).values.astype(float);x=X.values[:,None];print(f(K).round(3),f(np.c_[np.ones(len(x)),x,x**2]).round(3),f(np.c_[K,x,x**2]).round(3),f(np.c_[K,x,x**2,np.log(s.L)]).round(3))
