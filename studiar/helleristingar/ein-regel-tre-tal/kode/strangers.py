"""Three plain questions to the clear figures. How often do two from different continents, with equally many limbs, have the same form? How many figures of a kind have every limb on one line, and how many would by the count? How many different forms should so many figures cover?"""
import sys,json;sys.path.insert(0,'work')
from triangle import *
K4=range(4,13);D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(4,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);C=A[A['c1.0']==A.cub_t33].copy();rng=np.random.default_rng(12);R=dict(share={},line={},forms={})
LINE={k:forms(k,True)[int(np.atleast_1d(ONE_[k])[0])] for k in KK};LINE.update({4:forms(4,True)[0],5:forms(5,True)[0]});C['line']=[c==LINE[k] for k,c in zip(C.k_t33,C.cub_t33)]
def alike(q,w):
    """pairs from different continents, every site weighted by w"""
    X=pd.crosstab([q.by,q.continent],q.cub_t33);W=w.reindex(X.index.get_level_values(0)).to_numpy()[:,None];Y=pd.DataFrame(X.to_numpy()*W,index=X.index.get_level_values(1)).groupby(level=0).sum().to_numpy();t=Y.sum(0);n=Y.sum(1);return float((t@t-(Y**2).sum())/(n.sum()**2-(n**2).sum()))
S=pd.Index(C.by.unique());one_=pd.Series(1.,S)
B=[pd.Series(rng.exponential(size=len(S)),S) for _ in range(400)]
for k in K4:
    q=C[C.k_t33==k];b=[alike(q,w) for w in B];p=np.asarray(LAW[k]);r=float(q.line.mean());R['share'][k]=dict(n=len(q),rock=alike(q,one_),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),count=float((p**2).sum()),line=r,toss_row=float(-np.log2(r)));v=R['share'][k];print(k,'limbs n',len(q),'strangers on rock %.0f [%.0f-%.0f], by the count %.0f | on one line %.0f, worth %.2f tosses'%(100*v['rock'],100*v['lo'],100*v['hi'],100*v['count'],100*r,v['toss_row']))
q=C[C.k_t33==12];p=q[~q.line].cub_t33.value_counts();print('twelve limbs: a form that branches is worth on average %.1f tosses'%-(p/len(q)*np.log2(p/len(q))).sum().__truediv__(p.sum()/len(q)))
law1=lambda q:float(np.mean([np.asarray(LAW[k])[np.atleast_1d(ONE_[k])].sum() for k in q.k_t33]))
E=C[C.k_t33>=6];g=E[E.mclass=='caprid']
for n,q in (('all',E),('people',E[E.mclass=='anthropomorph']),('ships',E[E.mclass=='bronze_age_ship']),('goats',g),('Syunik',g[(g.country=='AM')&(g.source=='armenia-syunik')]),('Indus',g[g.country=='PK']),('Altai',g[(g.country=='RU')&g.source.isin(['altai-kyzyl-kel','kalbak-tash-kubarev'])])):
    R['line'][n]=dict(n=len(q),found=float(q.line.mean()),count=law1(q));print(n,len(q),'on one line %.1f of 100, by the count %.1f'%(100*q.line.mean(),100*law1(q)))
def cover(N,w,B=4000):
    t=0
    for k,n in N.items(): p=np.asarray(LAW[k],float)*(1-w);r=np.atleast_1d(ONE_[k]) if k in KK else [0];p[r]+=w/len(r);t=t+(rng.multinomial(n,p/p.sum(),size=B)>0).sum(1)
    return [float(t.mean()),*map(float,np.percentile(t,[2.5,97.5]))]
solid=(C.share>=.97)&(C.ink/C.area>=.95)&(C.holes<=1)&(C.rough<1.12)
for n,q in (('clear',C),('solid',C[solid]),('all',A)):
    N={k:int((q.k_t33==k).sum()) for k in K4};f=sum(q[q.k_t33==k].cub_t33.nunique() for k in K4);R['forms'][n]=dict(found=int(f),count=cover(N,0.),rows=cover(N,.4));print(n,'forms found',f,'expected by the count %.1f [%.0f-%.0f], with four rows in ten %.1f [%.0f-%.0f]'%(*R['forms'][n]['count'],*R['forms'][n]['rows']))
json.dump(R,open('work/strangers.json','w'),indent=1)
