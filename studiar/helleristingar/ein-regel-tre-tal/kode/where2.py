"""Equal chance per stretch or per unit of length? Grow figures under each rule, match limb length to what each family has, compare the forms."""
import sys,pickle;sys.path.insert(0,'work')
from base import *;from where_check import grow_tree,seen;from form import canon;from joblib import Parallel,delayed
def measure(E):
    """form, number of tips, limb length relative to the longest path (median over limbs that are not its ends)"""
    A={}
    for u,v,l in E: A.setdefault(int(u),{})[int(v)]=float(l);A.setdefault(int(v),{})[int(u)]=float(l)
    def far(a):
        D={a:0.};st=[a]
        while st:
            u=st.pop()
            for v,l in A[u].items():
                if v not in D: D[v]=D[u]+l;st.append(v)
        b=max(D,key=D.get);return b,D[b]
    T=[u for u in A if len(A[u])==1];a,_=far(T[0]);b,ax=far(a);x=[next(iter(A[t].values()))/ax for t in T if t not in(a,b)];return canon({u:list(v) for u,v in A.items()}),len(T),float(np.mean(x)) if x else np.nan
def sim(rule,med,sd,K,seed,n=1500):
    r=np.random.default_rng(seed);o=[]
    for _ in range(n):
        E=seen(grow_tree(int(r.choice(K)),rule,med,sd,r),.033)
        if len(E)>8: o.append(measure(E))
    return rule,med,pd.DataFrame(o,columns=['cub_t33','k_t33','l'])
def real(a,want):
    o=[]
    for r in pickle.load(open(f'work/g/{a}.pkl','rb')):
        if r['i'] in want and 'err' not in r:
            m=r['m'][.033];o.append((r['i'],)+measure(m['E']))
    return o
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.half==0)&D.k_t33.between(6,12)&(D.split_t33==0)];K=E.k_t33.to_numpy();G=[.03,.05,.08,.12,.18,.27,.4,.6]
    S=Parallel(3)(delayed(sim)(rule,m,.6,K,j) for rule in ('length','stretch') for j,m in enumerate(G))
    for rule,m,d in S:
        d=d[d.k_t33.between(6,12)];print(f'{rule:8s} drawn {m:.2f} seen {d.l.median():.3f} mean {d.l.mean():.3f} n {len(d)} alpha {fit_alpha(tab(d)):.3f}')
    R=pd.DataFrame(sum(Parallel(3)(delayed(real)(a,set(E.i)) for a in range(4)),[]),columns=['i','c','k','l']).set_index('i');E=E.set_index('i').join(R.l)
    for f,g in E.groupby('family'): print(f'{f:24s} limb length {g.l.median():.3f} mean {g.l.mean():.3f} alpha {fit_alpha(tab(g)):.3f}')
    E['q']=E.groupby('k_t33').l.rank(pct=True)
    for a in range(5): g=E[(E.q>a/5)&(E.q<=(a+1)/5)];print('fifth',a+1,'limb length',round(g.l.median(),3),'alpha',round(fit_alpha(tab(g)),3),{f:round(fit_alpha(tab(g[g.family==f])),3) for f in ('human','animal','vessel')})
