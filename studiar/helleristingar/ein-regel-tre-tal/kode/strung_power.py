"""If makers had liked likeness, or put the joints in a certain order, would it survive our reading? Drawings of known form are weighted as if they had come from such makers, and read."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
from strung2 import *
import glob
cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked']
R=pd.read_pickle('work/more.pkl')[cols];cr=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=cols)
W=pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[]),columns=['al','k','true','kr','read','c10','c15','c20','maxr','asked'])
A=pd.concat([R,cr,W],ignore_index=True);A=A[A.true.notna()&A.c10.notna()&A.kr.between(6,12)];print('drawings',len(A))
from mlib import table
SZ={q['code']:q['size'] for k in range(4,17) for q in table(k)}
A['t']=[cn(c) for c in A.true];A['size']=A.t.map(SZ);tr={c:read(c) for c in A.t.unique()}
def pairs(T): return sum(1 for u in T if len(T[u])>1 and sum(len(T[v])==1 for v in T[u])==2)
A['np']=A.t.map({c:pairs(T) for c,T in tr.items()});A['kt']=A.t.map({c:sum(len(v)==1 for v in T.values()) for c,T in tr.items()});A['d']=A['size']-A.np
Q=[KEY.get((int(k),cn(c))) for k,c in zip(A.kr,A.c10)];A['s']=[q[0] if q else None for q in Q];A['j']=[q[1] if q else -1 for q in Q];X=A[A.s.map(lambda s:s in PR if s is not None else False)].copy();print('that can tell',len(X))
D0={s:np.array([a for a,_ in v]) for s,v in S0.items()}
X['dr']=[D0[s][j] for s,j in zip(X.s,X.j)]
def price(w):
    N={};V=(w*X.dr).sum()
    for s,g in w.groupby(X.s): N[s]=g.sum()
    th=np.log(.5)
    for _ in range(80):
        g=V;h=1e-9
        for s,n in N.items(): d=D0[s];l=d*th;l=l-l.max();p=np.exp(l);p/=p.sum();m=(p*d).sum();g-=n*m;h+=n*((p*d*d).sum()-m*m)
        z=float(np.clip(g/h,-1,1));th+=z
        if abs(z)<1e-9: break
    return np.exp(th)
rng=np.random.default_rng(1)
for f in (.7,1.,1.1,1.25,1.5,2.,3.):
    w=pd.Series(f**X.d.values,index=X.index);w=w/w.groupby([X.kt,X.np]).transform('sum')*w.groupby([X.kt,X.np]).transform('size');b=[]
    for _ in range(40): r=pd.Series(rng.multinomial(len(X),np.ones(len(X))/len(X)),index=X.index);b.append(price(w*r))
    print(f'makers for whom a mirror costs {.5*f:.2f}: read as {price(w):.3f} [{np.percentile(b,2.5):.3f}-{np.percentile(b,97.5):.3f}]',flush=True)
