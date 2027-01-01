import sys;sys.path.insert(0,'work')
from joints import *
E,M,C,S,Z=sets();U=E[E['c1.0']==E.cub_t33]
def qs(E,name):
    """questions about the joints and about the stringing, per 100 figures, when the count is known"""
    j=E.j.to_numpy();x=np.bincount(j,minlength=LL.shape[1]).astype(float);a=b=t=0.;multi=0
    for g,ix,c,p,_ in CLS:
        o=x[ix]
        if o.sum()==0: continue
        pj=np.bincount(c,weights=p);q=p/pj[c];J=np.bincount(c,weights=o);nn=np.bincount(c)
        a+=-(o*np.log2(np.maximum(p,1e-300))).sum();b+=-(o[nn[c]>1]*np.log2(q[nn[c]>1])).sum();multi+=J[nn>1].sum()
    n=len(j);print(f'{name}: n {n}, by the count {100*a/n:.0f} questions of 100 figures, of them on stringing {100*b/n:.1f}; figures whose joints can be strung in two ways or more {int(multi)}')
qs(U,'clear');qs(E,'all')
s=E.source.astype(str);c=E.catalogue;A=c.isin(['caprid','quadruped_other']);sy=s=='armenia-syunik';al=s.str.contains('altai|kalbak|kyzyl');ind=s.str.contains('manp|hodar|thalpan|indus')
print('half breadth, median: Syunik %.3f Altai %.3f Indus %.3f'%tuple(E[A&m].maxr.median() for m in (sy,al,ind)))
for a,b in ((0,.055),(.055,.085),(.085,.2)):
    print(f'half breadth {a}-{b}:',' | '.join(f"{n} {say(fit(E[A&m&(E.maxr>=a)&(E.maxr<b)],'by',100))}" for n,m in (('Syunik',sy),('Altai',al),('Indus',ind))))
g=lambda q:f"{(q.k_t33==7).sum()} with seven limbs, {sum(PAIR[7][IX[7][t]]==3 for t in q[q.k_t33==7].cub_t33)} in three pairs"
for n,m in (('Syunik',sy),('Altai',al),('Indus',ind)): print(n,'clear other animals',g(U[(U.mclass=='quadruped_other')&s.reindex(U.index).isin(s[m].unique())]),'| goats',g(U[(U.mclass=='caprid')&s.reindex(U.index).isin(s[m].unique())]))
an=U[U.mclass.isin(['caprid','quadruped_other'])];print('clear animals together',say(fit(an)),'| without Syunik',say(fit(an[an.source.astype(str)!='armenia-syunik'])))
six=an[an.k_t33==6];print('six limbs, animals',len(six),sum(PAIR[6][IX[6][t]]==3 for t in six.cub_t33))
Mm=M[M.set.str.contains('mammal')];cc=Mm[Mm['c1.0']==Mm.cub_t33];print('mammals clear',len(cc),'six limbs',(cc.k_t33==6).sum(),sum(PAIR[6][IX[6][t]]==3 for t in cc[cc.k_t33==6].cub_t33));print(M.columns.tolist())
