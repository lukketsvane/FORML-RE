"""Where does a limb sit? Take one limb away and look at the figure that is left: was the limb on an inner stretch or on another limb, against equal chance per stretch and equal chance per unit of length."""
import sys,pickle;sys.path.insert(0,'work')
from base import *
def remove(N,E):
    """for every tip of a cubic tree: (attached to an inner stretch?, inner share of what is left by count, by length, limb length, joint position)"""
    A={}
    for u,v,l in E: A.setdefault(int(u),{})[int(v)]=float(l);A.setdefault(int(v),{})[int(u)]=float(l)
    T=[u for u in A if len(A[u])==1];k=len(T);tot=sum(e[2] for e in E);out=sum(next(iter(A[t].values())) for t in T);R=[]
    for t in T:
        j,l=next(iter(A[t].items()))
        if len(A[j])!=3: continue
        n=[u for u in A[j] if u!=t];tips=[u for u in n if len(A[u])==1];inner=not tips
        # inner length of the rest: all inner stretches, minus the stretch that becomes part of a limb when the limb sat on a limb
        I=tot-out;I2=I if inner else I-sum(A[j][u] for u in n if len(A[u])>1)
        R.append((inner,(k-4)/(2*k-5),I2/(tot-l),l,tot-l))
    return R
def part(a,want):
    o=[]
    for r in pickle.load(open(f'work/g/{a}.pkl','rb')):
        if r['i'] not in want or 'err' in r: continue
        m=r['m'][.033]
        if m['k']<5: continue
        L=m['E'][:,2].sum()
        for x in remove(m['N'],m['E']): o.append((r['i'],m['k'])+x+(L,))
    return o
def table(want):
    from joblib import Parallel,delayed
    return pd.DataFrame(sum(Parallel(4)(delayed(part)(a,want) for a in range(4)),[]),columns=['i','k','inner','count','length','l','rest','L'])
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup&(D.half==0)&D.k_t33.between(5,20)];W=table(set(U.i));M=U.set_index('i')
    for c in ('family','continent','mclass'): W[c]=W.i.map(M[c])
    W.to_parquet('work/where0.parquet');W['kb']=pd.cut(W.k,[4,5,6,7,8,10,12,15,20])
    def show(g): return g.groupby(level=0) if False else None
    print(W.groupby('kb',observed=True)[['inner','count','length']].mean().round(3).assign(n=W.groupby('kb',observed=True).i.nunique()).to_string())
    X=W[W.k>=6];w=1/X.k
    for c in ('family','continent'): print(X.groupby(c)[['inner','count','length']].mean().round(3).assign(n=X.groupby(c).i.nunique()).to_string())
    G=X.groupby('mclass')[['inner','count','length']].mean().assign(n=X.groupby('mclass').i.nunique());G=G[G.n>=60].sort_values('inner');print(G.round(3).to_string());print('across motif classes r inner~length',np.corrcoef(G.inner,G.length)[0,1],'r inner~count',np.corrcoef(G.inner,G['count'])[0,1])
