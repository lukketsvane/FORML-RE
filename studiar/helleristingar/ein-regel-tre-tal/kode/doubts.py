"""Doubts that a reader who knows rock art will have, each put to the figures. What is left without the Brandberg? What does each book on goats say by itself, when its pages are resampled? Are boats outside Scandinavia rows too? How many of the sites are pages of a book? How well do two tracings of one carving agree? And what should be found by anyone who tries with seven limbs?"""
import sys,json,re;sys.path.insert(0,'work')
from traditions import *
from scipy.stats import binom
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup].copy();LN={k:forms(k,True)[int(np.atleast_1d(ONE_[k])[0])] for k in KK};PL={k:float(np.asarray(LAW[k])[np.atleast_1d(ONE_[k])[0]]) for k in KK}
A['line']=[LN.get(k)==c for k,c in zip(A.k_t33,A.cub_t33)];E=A[A.k_t33.between(6,12)&(A['c1.0']==A.cub_t33)].copy();R={};rng=np.random.default_rng(5);c=np.array([0,1.,0]);count_line=lambda q:float(np.mean([PL[k] for k in q.k_t33]))
bb=lambda q:(q.country=='NA')&q.source.str.contains('brandberg')
for n,q in (('painted',E[E.technique=='painting']),('people',E[E.mclass=='anthropomorph'])):
    w=q[~bb(q)];O=tab(w);R[n]=dict(n=len(q),brandberg=int(bb(q).sum()),without=len(w),off=off(O,c),luck=chance(O,c,rng,400));print(n,R[n])
p=A[(A.mclass=='anthropomorph')&(A.k_t33==6)];R['six']=dict(on=[int(p.line[bb(p)].sum()),int(bb(p).sum())],off=[int(p.line[~bb(p)].sum()),int((~bb(p)).sum())],africa=int((p.continent=='Africa').sum()));print('people with six limbs, on one line: on the Brandberg %d of %d, elsewhere %d of %d; in Africa %d'%(*R['six']['on'],*R['six']['off'],R['six']['africa']))
page=lambda i:re.sub(r'-\d+$','',i)
def book(q,B=1000):
    """share that follows again, with the pages of the books resampled"""
    q=q.reset_index(drop=True);G=list(q.groupby(q.id.map(page)).indices.values());r=np.random.default_rng(3);b=[100*w2(tab(q.iloc[np.concatenate([G[j] for j in r.integers(len(G),size=len(G))])]),200) for _ in range(B)];z=q[q.k_t33.isin([7,8])];return dict(n=len(q),pages=len(G),again=100*w2(tab(q)),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),line78=100*float(z.line.mean()),count78=100*count_line(z),n78=len(z))
g=E[E.mclass=='caprid'];f=E[E.mclass=='quadruped_other'];GE=['armenia-geghama-1971','geghama-martirosyan'];AL=['altai-kyzyl-kel','kalbak-tash-kubarev'];R['goats']={};print('goats by continent',g.continent.value_counts().to_dict());R['goats outside Asia']=int((g.continent!='Asia').sum())
for n,s in (('Syunik',['armenia-syunik']),('Geghama 1971',GE[:1]),('Geghama 1981',GE[1:]),('Geghama',GE),('Kyzyl-Kel',AL[:1]),('Kalbak-Tash',AL[1:]),('Altai',AL),('Indus',['manp-indus'])): R['goats'][n]=v=book(g[g.source.isin(s)]);print('goats',n,'n %d, %d pages: again %.0f [%.0f-%.0f]; with 7 or 8 limbs %.0f of 100 on one line, the count %.0f (n %d)'%tuple(v.values()))
for n,s in (('Syunik',['armenia-syunik']),('Altai',AL)): R['other four-legged '+n]=v=book(f[f.source.isin(s)]);print('other four-legged',n,'n %d, %d pages: again %.0f [%.0f-%.0f]'%tuple(v.values())[:5])
b=E[E.mclass.isin(['stone_age_boat','boat'])&~E.country.isin(['SE','NO','DK'])];R['boats']=dict(n=len(b),countries=b.country.value_counts().to_dict(),line=int(b.line.sum()),count=float(sum(PL[k] for k in b.k_t33)));s=E[E.mclass=='bronze_age_ship'];R['ships']=s.country.value_counts().to_dict();print('boats elsewhere',R['boats'],'ships',R['ships'])
pg=lambda x:bool(re.search(r'\bp\.\s*\d|^Plate \d|Panel p\d',str(x)));bare=lambda x:re.sub(r'^Plate \d+\s*|\s*\(Panel p\d.*$|,?\s*\(?p\.\s*\d.*$','',str(x)).strip()
for n,q in (('people with six limbs',p),('clear',E),('goats',g)): u=pd.Series(q.site.dropna().unique());R['sites, '+n]=dict(names=len(u),pages=int(u.map(pg).sum()),places=int(u.map(bare).nunique()));print(n,R['sites, '+n])
P=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else '/home/user/FORML-RE/studiar/helleristingar/utforskingar/hender/dobbeltregistreringar.csv');M=D.set_index('id');P=P[P.figur_a.isin(M.index)&P.figur_b.isin(M.index)&(P.slag=='uavhengig')];a,b=M.loc[P.figur_a],M.loc[P.figur_b];ok=(a.share.to_numpy()>=.8)&(b.share.to_numpy()>=.8);a,b=a[ok],b[ok];x,y=a.k_t33.to_numpy(),b.k_t33.to_numpy();same=a.cub_t33.to_numpy()==b.cub_t33.to_numpy();m=((x>=6)&(x<=12))|((y>=6)&(y<=12));e=(x==y)&(x>=6)&(x<=12)
R['two tracings']=dict(pairs=len(x),equal=int((x==y).sum()),within_one=int((abs(x-y)<=1).sum()),with_6_to_12=int(m.sum()),equal_6_to_12=int(e.sum()),same_form=int((e&same).sum()));print(R['two tracings'])
Y=grow(1e-9,12)
for k in (6,7):
    B=binom(50,PL[k]);q=E[E.k_t33==k];h=q[q.mclass=='anthropomorph'];s=q[q.mclass=='bronze_age_ship'];R[f'field {k}']=dict(expect=50*PL[k],lo=int(B.ppf(.025)),hi=int(B.ppf(.975)),ends=50*float(np.asarray(Y[k])[np.atleast_1d(ONE_[k])[0]]),people=50*float(h.line.mean()),ships=50*float(s.line.mean()));print(k,'limbs, 50 figures:',R[f'field {k}'])
q=np.asarray(LAW[12]);R['fifteen']=float((q*(1-(1-q)**15)).sum());print('that one of 15 figures with twelve limbs matches a given one, by the count %.2f'%R['fifteen'])
json.dump(R,open('work/doubts.json','w'),indent=1)
# second round: people who are painted and people who are not; the stricter cut; six limbs; what the number of limbs hides; how far the two halves share places
R=json.load(open('work/doubts.json'));ends=np.array([1.,0,0])
h=E[E.mclass=='anthropomorph'];pt=h.technique=='painting'
for n,q in (('people, painted',h[pt]),('people, not painted',h[~pt])): O=tab(q);R[n]=dict(n=len(q),off=float(off(O,c)),luck=chance(O,c,rng,600),ends=float(off(O,ends)),ends_luck=chance(O,ends,rng,300),brandberg=int(bb(q).sum()),carved=int(q.technique.isin(['engraving','pecking']).sum()));print(n,R[n])
Z=E[E['c1.5']==E.cub_t33]
for n,q in (('people',Z[Z.mclass=='anthropomorph']),('painted',Z[Z.technique=='painting']),('goats',Z[Z.mclass=='caprid']),('ships',Z[Z.mclass=='bronze_age_ship'])): O=tab(q);R['strict '+n]=dict(n=len(q),off=float(off(O,c)),luck=chance(O,c,rng,600));print('stricter cut,',n,R['strict '+n])
R['strict all']=len(Z);print('stricter cut, all',len(Z))
s=h[h.k_t33==6].reset_index(drop=True);s['by']=s.source.astype(str)+'|'+s.site.astype(str);gg=list(s.groupby('by').indices.values());L=s.line.to_numpy();b=[L[np.concatenate([gg[j] for j in rng.integers(len(gg),size=len(gg))])].mean() for _ in range(4000)];R['clear six']=dict(n=len(s),line=int(L.sum()),lo=100*float(np.percentile(b,2.5)),hi=100*float(np.percentile(b,97.5)),p=float(np.mean(np.array(b)>=6/7)));t=h[h.k_t33==10];R['clear ten']=[int(t.line.sum()),len(t)];print('clear people with six limbs',R['clear six'],'with ten',R['clear ten'])
C=A[(A['c1.0']==A.cub_t33)&(A.k_t33>=4)]
for n,m in (('ships','bronze_age_ship'),('people','anthropomorph')): q=C[C.catalogue==m];R['limbs of '+n]=dict(n=len(q),nine=100*float((q.k_t33>=9).mean()),four_five=100*float((q.k_t33<=5).mean()),n412=int((q.k_t33<=12).sum()),four_five_412=100*float((q.k_t33[q.k_t33<=12]<=5).mean()));print('by the catalogue, clear',n,R['limbs of '+n])
F=A[A.k_t33.between(4,12)];print(F.half.value_counts().to_dict());u=F.source.astype(str)*0+F.site.map(bare);op=set(u[F.half==0]);se=F.half==1;R['sealed places seen']=100*float(u[se].isin(op).mean());nm=set(F.site[F.half==0]);R['sealed names seen']=100*float(F.site[se].isin(nm).mean());print('of 100 sealed figures, from places the open half had seen: %.1f (by name %.1f)'%(R['sealed places seen'],R['sealed names seen']))
json.dump(R,open('work/doubts.json','w'),indent=1)
# how many strangers with twelve limbs before the odds are even that one has the form of a given figure, on rock and by the count
w=E[E.k_t33==12];f=w.cub_t33.to_numpy();ct=w.continent.to_numpy();r=np.random.default_rng(8);R['one of m strangers, on rock']={}
for m in (1,2,3,4): R['one of m strangers, on rock'][str(m)]=float(np.mean([any(f[r.choice(np.flatnonzero(ct!=ct[i]),m)]==f[i]) for i in r.integers(len(w),size=20000)]))
R['one of m strangers, by the count']={str(m):float((q12*(1-(1-q12)**m)).sum()) for q12 in [np.asarray(LAW[12])] for m in (10,14,15,16)};print('one of m strangers with twelve limbs has the form of a given figure: on rock',R['one of m strangers, on rock'],'by the count',R['one of m strangers, by the count'],'clear figures with twelve limbs',len(w))
json.dump(R,open('work/doubts.json','w'),indent=1)
