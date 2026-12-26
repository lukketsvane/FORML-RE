"""One animal, four accents: do the three places other than Syunik differ from each other beyond luck? One weight against one for each place; luck from throwing at the common weight, and from dealing whole sites out by lot."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[(E['c1.0']==E.cub_t33)&(E.mclass=='caprid')].reset_index(drop=True);s=E.source.astype(str)
B={'Syunik':'^armenia-syunik$','Geghama':'geghama','Indus':'manp|hodar|thalpan|indus','Altai':'altai|kalbak|kyzyl'};Q={n:E[s.str.contains(p)] for n,p in B.items()}
def lr(Xs): return 2*(sum((LT@x).max() for x in Xs)-(LT@sum(Xs)).max())
rng=np.random.default_rng(4)
def test(names):
    Xs=[vec(Q[n]) for n in names];o=lr(Xs);i=best(sum(Xs));t=[lr([throw(x,T[i],rng) for x in Xs]) for _ in range(500)]
    # whole sites dealt out: each site keeps its figures; a place gets sites until it has about as many figures as it had
    S=[(vec(g),len(g)) for n in names for _,g in Q[n].groupby('by')];n0=[len(Q[n]) for n in names];z=[]
    for _ in range(500):
        p=rng.permutation(len(S));Y=[np.zeros(N0) for _ in names];c=np.zeros(len(names))
        for j in p:
            r=np.argmax(np.array(n0)-c);Y[r]+=S[j][0];c[r]+=S[j][1]
        z.append(lr(Y))
    print(names,[len(Q[n]) for n in names],'weights',[round(float(W[best(x)]),2) for x in Xs],'common %.2f'%W[i],'| ratio %.1f, luck 95 in 100 below %.1f, p %.3f | whole sites dealt out: below %.1f, p %.3f'%(o,np.percentile(t,95),(1+sum(a>=o for a in t))/501,np.percentile(z,95),(1+sum(a>=o for a in z))/501),flush=True)
test(['Syunik','Geghama','Indus','Altai']);test(['Geghama','Indus','Altai']);test(['Geghama','Indus']);test(['Indus','Altai']);test(['Syunik','Geghama'])
for n in Q:
    q=Q[n][Q[n].k_t33==7];a=sum(PAIR[7][IX[7][c]]==3 for c in q.cub_t33);q6=Q[n][Q[n].k_t33==6];b=sum(PAIR[6][IX[6][c]]==3 for c in q6.cub_t33);print(n,'seven limbs',a,'of',len(q),'| six limbs',b,'of',len(q6),'| sites',Q[n].by.nunique())
