"""The answer in figures of a hundred: how many could have come from the count, and how many rows there are too many. Clear figures with six to twelve limbs."""
import sys,json;sys.path.insert(0,'work')
from openw import *
E,M,C,S,Z=sets();CL=lambda q:q[q['c1.0']==q.cub_t33];c=E.mclass;row={k:[i for i,p in enumerate(PAIR[k]) if p==2][0] for k in range(6,13)}
def ans(q,by=None,B=1000,seed=2):
    k=q.k_t33.to_numpy();i=np.array([IX[a][b] for a,b in zip(k,q.cub_t33)]);n=len(k);tv=0;rows=0;cnt=0;forms=0
    for a in range(6,13):
        m=k==a
        if not m.any(): continue
        o=np.bincount(i[m],minlength=len(LAW[a]));e=m.sum()*LAW[a];tv+=np.abs(o-e).sum()/2;rows+=o[row[a]];cnt+=e[row[a]]
    r=dict(n=n,change=100*tv/n,rows=100*rows/n,rows_count=100*cnt/n,too_many=100*(rows-cnt)/n)
    u,h=np.unique(q[by] if by else np.arange(n),return_inverse=True);y=np.array([(j==row[a])-LAW[a][row[a]] for a,j in zip(k,i)]);S_=np.bincount(h,weights=y);N=np.bincount(h);g=np.random.default_rng(seed);b=[]
    for _ in range(B): w=g.integers(len(u),size=len(u));b.append(100*S_[w].sum()/N[w].sum())
    r['lo'],r['hi']=np.percentile(b,[2.5,97.5]).tolist()
    # luck: as many figures thrown by the count
    g=np.random.default_rng(1);r['luck']=float(np.mean([sum(np.abs(g.multinomial((k==a).sum(),LAW[a])-(k==a).sum()*LAW[a]).sum()/2 for a in range(6,13)) for _ in range(200)]))*100/n
    return r
O={}
for n,q in {'all rock':E,'ships':E[c=='bronze_age_ship'],'goats':E[c=='caprid'],'four-legged':E[c=='quadruped_other'],'painted':E[E.technique=='painting'],'people':E[c=='anthropomorph'],'mammals':M[M.set.str.contains('mammal')],'chairs':C}.items():
    O[n]=ans(CL(q),'by' if 'by' in q else None);r=O[n];print(f"{n:12s} n {r['n']:5d} | to change {r['change']:.1f} (luck {r['luck']:.1f}) | rows {r['rows']:.1f}, by the count {r['rows_count']:.1f}, too many {r['too_many']:.1f} [{r['lo']:.1f} {r['hi']:.1f}]")
a=CL(E);p=a.technique=='painting';br=a.source.astype(str).str.contains('brandberg')
for n,q in {'painted, not Brandberg':a[p&~br],'without ships':a[a.mclass!='bronze_age_ship'],'no ships, goats, four-legged':a[~a.mclass.isin(['bronze_age_ship','caprid','quadruped_other'])],'pecked':a[a.technique=='pecked']}.items():
    if len(q): r=ans(q,'by');print(f"{n:28s} n {r['n']:5d} | to change {r['change']:.1f} (luck {r['luck']:.1f}) | rows {r['rows']:.1f}, count {r['rows_count']:.1f}, too many {r['too_many']:.1f} [{r['lo']:.1f} {r['hi']:.1f}]")
json.dump(O,open('work/answer.json','w'),indent=1)
