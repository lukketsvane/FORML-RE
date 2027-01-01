import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
from deep import *;from bad6 import BAD as B6;from bad5 import BAD as B5
S=pd.read_pickle('deep/people/six0.pkl');P=pd.read_pickle('deep/people/half0.pkl');F=P[(P.k==5)&(P.score>=7.5)&(P.tilt.abs()<45)].copy();F['bL'],F['bR']=F.aL,F.aR;a5=pd.read_csv('deep/people/all5.csv',index_col=0);F['bad']=F.id.isin(set(a5.id.iloc[B5]));H=pd.concat([F,S]);H['na']=H.country=='NA';H['d']=(H.bL-H.bR).abs();H['near']=H.d<20;rng=np.random.default_rng(2)
N={'NA':'Namibia','PK':'Upper Indus','IN':'India','AM':'Armenia','SE':'Sweden','RU':'Siberia','AU':'Australia'};H['place']=H.country.map(N).fillna('other');H.to_pickle('deep/people/people0.pkl')
def ch(g): return sum((np.abs(q.bL.to_numpy()[:,None]-q.bR.to_numpy()[None])<20).mean()*len(q) for _,q in g.groupby('place'))/len(g)
def rs(g): ix=list(g.groupby('rock').indices.values());return g.iloc[np.concatenate([ix[j] for j in rng.integers(len(ix),size=len(ix))])]
def st(g): e,n=g[~g.na],g[g.na];mi=lambda q:((q.bL+q.bR)/2)[q.near];x=mi(e).to_numpy();band=max(((x>=b)&(x<b+30)).mean() for b in range(0,180,5));s=g[g.k==6];b=lambda q:(q.seat=='between').mean();md=lambda q:q.seat.isin(['between','head']).mean();s1,s2=s[~s.na],s[s.na];return np.array([e.near.mean(),ch(e),n.near.mean(),ch(n),e.near.mean()-ch(e)-n.near.mean()+ch(n),band,b(s1),b(s2),b(s1)-b(s2),md(s1),md(s2),np.corrcoef(e.bL,e.bR)[0,1],np.corrcoef(n.bL,n.bR)[0,1]])
nm=['else near','else chance','NA near','NA chance','diff of excess','band30','between else','between NA','diff','midline else','midline NA','r else','r NA']
for lab,g in(('auto',H),('clean',H[~H.bad])):
    s=st(g);b=np.array([st(rs(g)) for _ in range(400)]);q=np.percentile(b,[2.5,10,20,80,90,97.5],axis=0);print('==',lab,len(g),g.groupby('na').size().to_dict(),g.groupby('na').rock.nunique().to_dict())
    for i,n in enumerate(nm): print(f'{n:16s}{s[i]:.3f}  {q[:,i].round(3)}')
C=H[~H.bad];print(C.groupby('place').agg(n=('near','size'),near=('near','mean'),med=('d','median')).round(2));print({p:round(ch(g),2) for p,g in C.groupby('place')})
print(C[C.na].groupby('source').near.agg(['mean','size']).round(2));e=C[~C.na];print('paint elsewhere',e[e.technique=='painting'].groupby('source').near.agg(['mean','size']).round(2),e[e.technique=='painting'].near.mean());print(e.groupby('technique').near.agg(['mean','size']).round(2))
print('leave one out',min((e[e.source!=s].near.mean(),s) for s in e.source.unique()),max((C[C.na&(C.source!=s)].near.mean(),s) for s in C.source[C.na].unique()))
for c in('lean',): 
    u=C[C.tilt.abs()<=5];print('upright',u.groupby('na').near.agg(['mean','size']),{k:round(ch(g),2) for k,g in u.groupby('na')})
g=C.copy();g['gl']=g.bL-g.tilt;g['gr']=g.bR+g.tilt;print('against the vertical',((g.gl-g.gr).abs()<20).groupby(g.na).mean(),((g.bL-g.bR).abs()<20).groupby(g.na).mean())
x=((e.bL+e.bR)/2)[e.near];print('heights',len(x),np.histogram(x,np.arange(0,196,15))[0]);print(e[e.near].groupby('place').apply(lambda q:((q.bL+q.bR)/2).describe()[['count','25%','50%','75%']].round()))
c6=C[C.k==6];print(pd.crosstab(c6.na,c6.seat));print(c6.groupby('seat').e0len.median())
