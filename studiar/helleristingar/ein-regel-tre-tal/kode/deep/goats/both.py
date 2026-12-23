"""the goats of both halves together, once the second had been opened: the numbers in the text"""
import sys;sys.path.insert(0,'deep/goats')
from parts import *
t=pd.concat([table(0),table(1)],ignore_index=True);t=t[t.reg!='other'].copy();t['ly']=[foot(lines()[f]) for f in t.id];t=tidy(t).reset_index(drop=True);t.to_pickle('deep/goats/both.pkl');rng=np.random.default_rng(0)
def rs(q): ix=list(q.groupby('rock').indices.values());return q.iloc[np.concatenate([ix[j] for j in rng.integers(len(ix),size=len(ix))])]
print(len(t),'goats on',t.rock.nunique(),'plates',t.reg.value_counts().to_dict())
for c in ('horn','leg','tail'):
    for r in R4:
        q=t[t.reg==r];q=q[q['tail']>0] if c=='tail' else q;f=(lambda z:float(np.exp(z[c].median()))) if c!='tail' else (lambda z:float(z[c].median()));b=np.percentile([f(rs(q)) for _ in range(400)],[2.5,97.5]);print(c,r,len(q),round(f(q),3),b.round(2),'middle half',np.round(np.exp(q[c].quantile([.25,.75])) if c!='tail' else q[c].quantile([.25,.75]),2).tolist())
def share(q,c):
    x=q[c].rank();g=x.groupby(q.reg);return 1-((x-g.transform('mean'))**2).sum()/((x-x.mean())**2).sum()
for c in ('leg','tail','horn'): q=t[t['tail']>0] if c=='tail' else t;s=[share(q.assign(reg=rng.permutation(q.reg)),c) for _ in range(200)];print('between the places',c,round(share(q,c),3),'by luck up to',round(float(np.percentile(s,97.5)),3))
R=(t.side>0);print('look right',R.mean().round(3),np.percentile([(rs(t).side>0).mean() for _ in range(400)],[2.5,97.5]).round(3),R.groupby(t.reg).agg(['sum','size','mean']).round(3).to_dict('index'))
ok=n=0;h=t.horn.values;G=t.reg.values;K=t.rock.values;res={r:[] for r in R4}
for i in range(len(t)):
    m=K!=K[i];L=[(lambda v:-(h[i]-v.mean())**2/(2*v.var())-.5*np.log(v.var()))(h[m&(G==r)]) for r in R4];res[G[i]].append(R4[int(np.argmax(L))]==G[i])
print('one goat placed by its horn',np.mean([np.mean(v) for v in res.values()]).round(3),{r:round(float(np.mean(v)),2) for r,v in res.items()})
for s,q in t.groupby('source'):
    if len(q)>=12: print('book',s,len(q),round(float(np.exp(q.horn.median())),2),round(float(np.exp(q.leg.median())),2))
