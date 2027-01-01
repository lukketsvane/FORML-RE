"""At equal breadth, which accents are left? Goats and other four-legged animals, clear, in three classes of breadth. One weight for each class against one for each class and place; luck from dealing figures out by lot inside each class, and whole sites."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[(E['c1.0']==E.cub_t33)&E.mclass.isin(['caprid','quadruped_other'])].reset_index(drop=True);s=E.source.astype(str)
B={'Syunik':'^armenia-syunik$','Geghama':'geghama','Indus':'manp|hodar|thalpan|indus','Altai':'altai|kalbak|kyzyl'}
E['place']='';
for n,p in B.items(): E.loc[s.str.contains(p),'place']=n
E=E[E.place!=''].reset_index(drop=True);E['c']=np.digitize(2*E.maxr,[.11,.17]);E['v']=[OFF[k]+IX[k][c] for k,c in zip(E.k_t33.astype(int),E.cub_t33)]
print(E.groupby(['mclass','place']).maxr.median().mul(2).round(3).to_dict())
rng=np.random.default_rng(5);cv=lambda v:np.bincount(v,minlength=N0).astype(float)
def ratio(v,c,p,P): 
    o=0
    for k in np.unique(c):
        m=c==k;Xs=[cv(v[m&(p==n)]) for n in P];o+=2*(sum((LT@x).max() for x in Xs)-(LT@sum(Xs)).max())
    return o
def test(q,P,B=400):
    q=q[q.place.isin(P)];v,c,p=q.v.to_numpy(),q.c.to_numpy(),q.place.to_numpy();o=ratio(v,c,p,P);ix=[np.flatnonzero(c==k) for k in np.unique(c)];z=[]
    for _ in range(B):
        u=p.copy()
        for i in ix: u[i]=rng.permutation(u[i])
        z.append(ratio(v,c,u,P))
    return o,np.percentile(z,95),(1+sum(a>=o for a in z))/(B+1)
for nm,q in (('goats',E[E.mclass=='caprid']),('goats and other four-legged',E)):
    print(nm)
    for n in B: print('  ',n,[(int(((q.place==n)&(q.c==k)).sum()),round(float(W[best(cv(q.v[(q.place==n)&(q.c==k)]))]),2)) for k in range(3)])
    for P in (['Syunik','Indus'],['Syunik','Geghama'],['Syunik','Altai'],['Geghama','Indus','Altai'],['Syunik','Geghama','Indus','Altai']):
        o,l,p=test(q,P);print('   at equal breadth',P,'ratio %.1f, luck 95 in 100 below %.1f, p %.3f'%(o,l,p),flush=True)
