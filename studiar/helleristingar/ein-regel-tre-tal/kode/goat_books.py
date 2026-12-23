import sys,json,re;sys.path.insert(0,'work')
from traditions import *
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);C=A[A.k_t33.between(4,12)&(A['c1.0']==A.cub_t33)];E=C[C.k_t33>=6].copy()
g=E[E.mclass=='caprid'];f=E[E.mclass=='quadruped_other']
for s in ('armenia-syunik','geghama-martirosyan','armenia-geghama-1971','altai-kyzyl-kel','kalbak-tash-kubarev','manp-indus'): q=g[g.source==s];print(s,len(q),q.id.sample(4,random_state=1).tolist(),q.site.astype(str).sample(2,random_state=1).tolist())
page=lambda i:re.sub(r'-\d+$','',i)
def ci(q,B=1000,seed=3):
    q=q.reset_index(drop=True);u=q.id.map(page);G=list(q.groupby(u).indices.values());r=np.random.default_rng(seed);b=np.array([w2(tab(q.iloc[np.concatenate([G[j] for j in r.integers(len(G),size=len(G))])]),200) for _ in range(B)]);return len(q),len(G),100*w2(tab(q)),*np.percentile(100*b,[2.5,97.5]),b
S={'Syunik':['armenia-syunik'],'Geghama 1971':['armenia-geghama-1971'],'Geghama 1981':['geghama-martirosyan'],'Geghama both':['armenia-geghama-1971','geghama-martirosyan'],'Kyzyl-Kel':['altai-kyzyl-kel'],'Kalbak-Tash':['kalbak-tash-kubarev'],'Altai both':['altai-kyzyl-kel','kalbak-tash-kubarev'],'Indus':['manp-indus']};R={}
for n,s in S.items(): R[n]=ci(g[g.source.isin(s)]);print('goats',n,'n %d pages %d again %.0f [%.0f-%.0f]'%R[n][:5])
d=100*(R['Syunik'][5]-R['Geghama both'][5]);print('Syunik minus Geghama %.0f [%.0f-%.0f]'%(R['Syunik'][2]-R['Geghama both'][2],*np.percentile(d,[2.5,97.5])));d=100*(R['Syunik'][5]-R['Altai both'][5]);print('Syunik minus Altai %.0f [%.0f-%.0f]'%(R['Syunik'][2]-R['Altai both'][2],*np.percentile(d,[2.5,97.5])))
for n,s in S.items():
    q=f[f.source.isin(s)]
    if len(q)>30: r=ci(q);print('other four-legged',n,'n %d pages %d again %.0f [%.0f-%.0f]'%r[:5])
