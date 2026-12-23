"""nests: every outermost ring with something in it. One line a nest: rings r, solids c, depth, code, and for solids side by side their places"""
from lib import *
def nests(e,minr=5.,mina=250,dot=150,big=100):
    o=[]
    for i,g in e.groupby('id',sort=False):
        L=g[['node','par','ink','area','inr','x','y','w','h']].values.tolist()
        if len(L)<4: continue
        T,R=tree(L,minr,mina,dot);tops=[p for p in T if any(f[1] for f in p[1])]
        for p in tops:
            if max(R[p[0]][7],R[p[0]][8])<big: continue
            W=[]
            def walk(q,dep,up):
                W.append((q,dep,up))
                for f in q[1]:
                    for s in f[1]: walk(s,dep+1,q[0])
            walk(p,1,-1);r=sum(1 for x in W if x[0][1]);kids=Counter(x[2] for x in W if x[2]>=0)
            n=len(W);dep=max(x[1] for x in W);k=[x for x in W if x[1]==2];b=R[p[0]]
            o.append(dict(id=i,node=p[0],code=code(p),n=n,r=r,c=n-r,depth=dep,maxf=max(len(x[0][1]) for x in W),tops=len(T),x=b[5],y=b[6],w=b[7],h=b[8],ink=b[3],in2=[[R[z[0][0]][m] for m in (3,5,6,7,8)] for z in k],
              kind='line' if dep==n else 'side' if dep==2 else 'both'))
    return pd.DataFrame(o)
def orders(n):
    """count: chances of line, side and both when each new ring falls in any field inside the outermost: 1, 1 and (n-1)!-2 orders of (n-1)!"""
    from math import factorial as f
    return (1/f(n-1),1/f(n-1),1-2/f(n-1)) if n>2 else (1,0,0)
if __name__=="__main__" and sys.argv[0].endswith("nests.py") and "fig" not in sys.argv[0]:
    d,e=load();q=nests(e);q=q.join(d[['mclass','country','region','source','rock','site','k']],on='id');q.to_pickle('deep/rings/nests0.pkl')
    print(len(q),q.id.nunique());z=q[q.maxf<=1];print(len(z))
    print(pd.crosstab(z.n.clip(upper=8),z.kind));print('rings only');print(pd.crosstab(z[z.c==0].n,z[z.c==0].kind));print('all, many fields');print(pd.crosstab(q.n.clip(upper=8),q.kind))
    print(pd.crosstab([z.r,z.c.clip(upper=5)],z.kind))
