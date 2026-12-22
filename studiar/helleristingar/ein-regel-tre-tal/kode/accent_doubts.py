"""Is the goats' accent the carvers'? What can be counted without a model: goats with seven or eight limbs. What the same books say of figures that are not animals. What is left when goats equally broad are compared. Flocks from one book, placed by what another book taught. Two fields on the upper Indus. And do the combs of Syunik come in one size or in many?"""
import sys,json;sys.path.insert(0,'work')
from traditions import *
from scipy.optimize import minimize
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);LN={k:forms(k,True)[int(np.atleast_1d(ONE_[k])[0])] for k in KK};PL={k:float(np.asarray(LAW[k])[np.atleast_1d(ONE_[k])[0]]) for k in KK}
A['line']=[LN[k]==c for k,c in zip(A.k_t33,A.cub_t33)];A['pl']=A.k_t33.map(PL);E=A[A['c1.0']==A.cub_t33].copy();G=E[E.mclass=='caprid'];src=lambda q,*s:q[q.source.isin(s)];R={}
PLACES={'Syunik':('armenia-syunik',),'Geghama':('geghama-martirosyan','armenia-geghama-1971'),'Indus':('manp-indus',),'Altai':('altai-kyzyl-kel','kalbak-tash-kubarev')}
def boot(q,f,B=1000,seed=1):
    q=q.reset_index(drop=True);g=list(q.groupby('by').indices.values());r=np.random.default_rng(seed);b=[f(q.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])]) for _ in range(B)];return [float(x) for x in np.nanpercentile(b,[2.5,97.5])]
rows=lambda q:100*q.line.mean()
print('goats with seven or eight limbs, how many of 100 have every limb on one line')
for n,s in PLACES.items(): q=src(G,*s);q=q[q.k_t33.isin([7,8])];lo,hi=boot(q,rows);R['rows '+n]=dict(n=len(q),rows=float(rows(q)),lo=lo,hi=hi,count=100*float(q.pl.mean()));print('  %-8s n %3d: %.0f [%.0f-%.0f], the count %.0f'%(n,*(R['rows '+n][k] for k in ('n','rows','lo','hi','count'))))
NOT={'anthropomorph','hunter_warrior','stupa','tamga','geometric','buddhist_figure','solar_symbol','sun_wheel','inscription','weapon','unclassified_motif','geometric_sign','sign','symbol'};print('figures that are not animals, in the same books')
for n in ('Indus',): # elsewhere they are too few, or too often animals under another name
    q=src(E,*PLACES[n]);v=q[q.mclass.isin(NOT)];g=q[q.mclass=='caprid'];r=dict(n=len(v),rows=float(rows(v)),count=100*float(v.pl.mean()),kinds=v.mclass.value_counts().to_dict(),goats=float(rows(g)),goats_count=100*float(g.pl.mean()))
    if len(v)>20: r['lo'],r['hi']=boot(v,rows)
    z=pd.concat([g.assign(g=1),v.assign(g=0)]).reset_index(drop=True);z['b']=pd.qcut(z.maxr,3,labels=False);z['kk']=z.k_t33.clip(upper=10);rng=np.random.default_rng(4);ix=[np.asarray(i) for i in z.groupby(['kk','b']).indices.values()];L=z.line.to_numpy(float);w=z.g.to_numpy();o=L[w==1].mean()-L[w==0].mean();c=0
    for _ in range(4000):
        u=w.copy()
        for i in ix: u[i]=rng.permutation(u[i])
        c+=L[u==1].mean()-L[u==0].mean()>=o
    r['p']=(c+1)/4001;R['not animals '+n]=r;print('  %-7s n %3d: %.0f, the count %.0f; goats %.0f, the count %.0f; as great a gap by luck, at equal limbs and breadth: %.4f'%(n,r['n'],r['rows'],r['count'],r['goats'],r['goats_count'],r['p']),r['kinds'])
# at equal breadth: the share that follows again depends on place and on the breadth of the body
names=['Syunik','Indus','Altai'];H=pd.concat([src(G,*PLACES[n]).assign(p=i) for i,n in enumerate(names)]).reset_index(drop=True);z=np.log(H.maxr.to_numpy());z=(z-z.mean())/z.std();M=np.column_stack([H.p==0,H.p==1,H.p==2,z]).astype(float);y=H.line.to_numpy();c=H.pl.to_numpy();sig=lambda x:1/(1+np.exp(-x))
def nll(t,M,y,c): w=sig(M@t);return -np.where(y,np.log(w+(1-w)*c),np.log((1-w)*(1-c)+1e-300)).sum()+1e-3*(t**2).sum()
def fit_(i,s=(1.,0.,-1.,-.5)): return minimize(nll,s,args=(M[i],y[i],c[i]),method='BFGS').x
t=fit_(slice(None));t0=minimize(nll,(1.,0.,-1.),args=(M[:,:3],y,c),method='BFGS');rng=np.random.default_rng(2);g=list(H.groupby('by').indices.values());S=np.array([fit_(np.concatenate([g[j] for j in rng.integers(len(g),size=len(g))]),t) for _ in range(400)]);R['equal breadth']={n:[float(100*sig(t[i])),*[float(x) for x in 100*np.percentile(sig(S[:,i]),[2.5,97.5])]] for i,n in enumerate(names)};R['equal breadth'].update(slope=float(t[3]),slope_lo=float(np.percentile(S[:,3],2.5)),slope_hi=float(np.percentile(S[:,3],97.5)),gain=float(t0.fun-nll(t,M,y,c)),syunik_over_altai=float((S[:,0]>S[:,2]).mean()),syunik_over_indus=float((S[:,0]>S[:,1]).mean()),median={n:float(H.maxr[H.p==i].median()) for i,n in enumerate(names)});print('at equal breadth',{k:np.round(v,3).tolist() if not isinstance(v,dict) else v for k,v in R['equal breadth'].items()})
for i,n in enumerate(names): m=np.median(z);a=H[(H.p==i)&(z<=m)];b=H[(H.p==i)&(z>m)];print('   %-7s thin n %d again %.0f, fat n %d again %.0f'%(n,len(a),100*w2(tab(a),200),len(b),100*w2(tab(b),200)))
# learn from one book in each country, place goats from the other
def odds(q,a,b): f=lambda w:np.where(q.line,np.log(w+(1-w)*q.pl),np.log(np.maximum((1-w)*(1-q.pl),1e-12)));return f(a)-f(b)
AM=[src(G,'armenia-syunik'),src(G,*PLACES['Geghama'])];AL=[src(G,s) for s in PLACES['Altai']];rng=np.random.default_rng(3);T={m:[] for m in (1,10,30)}
for i in (0,1):
    for j in (0,1):
        a,b=w2(tab(AM[i])),w2(tab(AL[j]));u,v=odds(AM[1-i],a,b),odds(AL[1-j],a,b)
        for m in T: s=u[rng.integers(len(u),size=(20000,m))].sum(1);r=v[rng.integers(len(v),size=(20000,m))].sum(1);ok=lambda d:((d>1e-12)+.5*(abs(d)<=1e-12)).mean();T[m].append(50*(ok(s)+ok(-r)))
R['across books']={str(m):float(np.mean(v)) for m,v in T.items()};R['across books, each']={str(m):[float(x) for x in v] for m,v in T.items()};print('flocks placed across books',R['across books'],R['across books, each'])
I=src(G,'manp-indus').copy();I['by']=I.locator.astype(str).str.replace(r',?\s*motif.*','',regex=True);B_={}
for n in ('Hodar','Thalpan'):
    q=I[I.site.astype(str).str.contains(n)].reset_index(drop=True);g=list(q.groupby('by').indices.values());r=np.random.default_rng(6);B_[n]=np.array([100*w2(tab(q.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])]),200) for _ in range(1000)]);b=B_[n];s=q[q.k_t33.isin([7,8])];R[n]=dict(n=len(q),pages=len(g),again=100*w2(tab(q)),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),n78=len(s),rows78=float(rows(s)),count78=100*float(s.pl.mean()),lat=float(q.lat.median()),lon=float(q.lon.median()));print(n,R[n])
R['Hodar over Thalpan']=float((B_['Hodar']>B_['Thalpan']).mean())
# and by a shuffle of the goats between the two fields, page by page, among goats with equally many limbs and much the same breadth
z=I[I.site.astype(str).str.contains('Hodar|Thalpan')].copy();z['h']=z.site.astype(str).str.contains('Hodar');z['kk']=z.k_t33.clip(upper=9);z['b']=pd.qcut(z.maxr,2,labels=False);L=z.line.to_numpy(float);w=z.h.to_numpy();ix=[np.asarray(i) for i in z.reset_index(drop=True).groupby(['kk','b']).indices.values()];d_=lambda u:sum(len(i)*(L[i][u[i]].mean()-L[i][~u[i]].mean()) for i in ix if 0<u[i].sum()<len(i))/len(L);o=d_(w);r=np.random.default_rng(7);c=0
for _ in range(4000):
    u=w.copy()
    for i in ix: u[i]=r.permutation(u[i])
    c+=d_(u)>=o
R['Hodar and Thalpan, equal limbs and breadth']=dict(gap=100*float(o),p=(c+1)/4001);print('Hodar over Thalpan in',R['Hodar over Thalpan'],R['Hodar and Thalpan, equal limbs and breadth'])
h=R['Hodar'];k=R['Thalpan'];d=np.radians([h['lat']-k['lat'],h['lon']-k['lon']]);km=2*6371*np.arcsin(np.sqrt(np.sin(d[0]/2)**2+np.cos(np.radians(h['lat']))*np.cos(np.radians(k['lat']))*np.sin(d[1]/2)**2));R['km']=float(km);print('kilometres between them %.0f'%km)
q=src(G,*PLACES['Syunik']);R['Syunik by limbs']={str(k):[int(v.line.sum()),len(v)] for k,v in q.groupby('k_t33')};print('Syunik, on one line, by limbs',R['Syunik by limbs'])
json.dump(R,open('work/accent_doubts.json','w'),indent=1)
