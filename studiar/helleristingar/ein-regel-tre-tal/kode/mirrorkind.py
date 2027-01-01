"""What a mirror costs, kind by kind, among figures whose joints can be strung in more ways than one. The count says .5. Limits from whole places."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work');sys.path.insert(0,'work')
from strung2 import *
D0={s:np.array([a for a,_ in v],float) for s,v in S0.items()}
def prep(k,c,by):
    q=[KEY.get((int(a),cn(b))) if isinstance(b,str) else None for a,b in zip(k,c)];ok=[x is not None and x[0] in PR for x in q]
    return pd.DataFrame(dict(s=[x[0] for x,o in zip(q,ok) if o],j=[x[1] for x,o in zip(q,ok) if o],by=[b for b,o in zip(by,ok) if o]))
def price(X,w=None):
    w=np.ones(len(X)) if w is None else w;d=np.array([D0[s][j] for s,j in zip(X.s,X.j)]) if 'd' not in X else X.d.to_numpy()
    V=(w*d).sum();N=np.bincount(X.si,weights=w,minlength=len(US));th=np.log(.5)
    for _ in range(60):
        g=V;h=1e-9
        for i in np.flatnonzero(N): dd=D0[US[i]];l=dd*th;p=np.exp(l-l.max());p/=p.sum();m=(p*dd).sum();g-=N[i]*m;h+=N[i]*((p*dd*dd).sum()-m*m)
        z=float(np.clip(g/h,-1,1));th+=z
        if abs(z)<1e-7: break
    return np.exp(th)
US=list(PR);SI={s:i for i,s in enumerate(US)}
E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(6,12)];c=E.mclass;rng=np.random.default_rng(2)
for n,q in {'ships':E[c=='bronze_age_ship'],'goats':E[c=='caprid'],'other four-legged':E[c=='quadruped_other'],'painted':E[E.technique=='painting'],'people':E[c=='anthropomorph'],'all rock':E}.items():
    X=prep(q.k_t33,q['c1.0'],q.place.astype(str));X['si']=X.s.map(SI);X['d']=[D0[s][j] for s,j in zip(X.s,X.j)];u,h=np.unique(X.by,return_inverse=True);b=[]
    for _ in range(60 if len(X)>4000 else 150): w=np.bincount(rng.integers(len(u),size=len(u)),minlength=len(u))[h].astype(float);b.append(price(X,w))
    print(f'{n:18s} figures {len(q)} with a choice {len(X)} | a mirror makes a form {price(X):.2f} times as common [{np.percentile(b,2.5):.2f} {np.percentile(b,97.5):.2f}]',flush=True)
