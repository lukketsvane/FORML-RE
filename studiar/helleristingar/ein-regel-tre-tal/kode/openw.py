"""What a pair weighs when no figure is left out. Close joints are left open: such a figure stands for every form it could come from, each inner stretch being equally likely to be the short one.
Run alone it prints the weights of kinds, of drawings thrown at equal chance, and by the number of limbs."""
import sys,json,pickle,glob;sys.path.insert(0,'work');sys.path.insert(0,'panel2/mirrors')
import mlib
from weight import *
from itertools import combinations
from math import comb
read,canon=mlib.read,mlib.canon;CN={}
def cn(c):
    if c not in CN: CN[c]=canon(read(c))
    return CN[c]
def merge(A,S):
    r={u:u for u in A}
    def f(x):
        while r[x]!=x: x=r[x]
        return x
    for u,v in S: r[f(u)]=f(v)
    B={}
    for u in A:
        for v in A[u]:
            if f(u)!=f(v): B.setdefault(f(u),[]).append(f(v))
    return B
def build():
    key={};rows=[]
    for k in K:
        t={}
        for i,c in enumerate(CODE[k]):
            A=read(c);I=[(u,v) for u in A for v in A[u] if u<v and len(A[u])>1 and len(A[v])>1]
            for s in range(len(I)+1):
                for S in combinations(I,s): t.setdefault((s,canon(merge(A,S))),np.zeros(len(CODE[k])))[i]+=1/comb(len(I),s)
        for (s,m),v in t.items(): key[k,m]=len(rows);rows.append(np.log(np.maximum(T[:,SL[k]]@v,1e-300)))
    return key,np.array(rows).T
try: KEY,LL=pickle.load(open('work/openw.pkl','rb'))
except FileNotFoundError: KEY,LL=build();pickle.dump((KEY,LL),open('work/openw.pkl','wb'))
def oid(q): return np.array([KEY.get((int(k),cn(c)),-1) if isinstance(c,str) else -1 for k,c in zip(q.k_t33,q['c1.0'])])
def fit(q,by='by',B=400,seed=5):
    j=q.j.to_numpy();u,h=np.unique(q[by].astype(str) if by else np.arange(len(q)),return_inverse=True);X=np.zeros((len(u),LL.shape[1]));np.add.at(X,(h,j),1.);L=LL@X.T;rng=np.random.default_rng(seed);n=len(u)
    b=[W[int(np.argmax(L@np.bincount(rng.integers(n,size=n),minlength=n)))] for _ in range(B)];return dict(n=len(q),places=n,w=float(W[int(np.argmax(L.sum(1)))]),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)))
say=lambda r:f"{r['w']:.2f} [{r['lo']:.2f} {r['hi']:.2f}] n {r['n']} places {r['places']}"
def sets():
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E['j']=oid(E);E=E[E.j>=0]
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.k_t33.between(6,12)].copy();M['j']=oid(M);M=M[M.j>=0]
    C=pd.read_parquet('work/o_chairs_open.parquet');C=C[C.k_t33.between(6,12)].copy();C['j']=oid(C);C=C[C.j>=0];S=pd.read_parquet('work/o_sketch_open.parquet');S=S[(S.share>=.8)&S.k_t33.between(6,12)].copy();S['j']=oid(S);S=S[S.j>=0]
    cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked'];R=pd.read_pickle('panel2/mirrors/more.pkl')[cols];c4=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=cols);w1=pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('panel2/weight/drawn_*.pkl'))),[]),columns=cols)
    Z={};
    for n,q in (('thrown a',R),('thrown b',c4[c4.al==.5]),('thrown c',w1[w1.al==1])): q=q[q.kr.between(6,12)&q.c10.notna()].copy();q['k_t33']=q.kr;q['c1.0']=q.c10;q['j']=oid(q);Z[n]=q[q.j>=0]
    return E,M,C,S,Z
if __name__=='__main__':
    print('w = 1 sums to one within limbs and merges',LL.shape);E,M,C,S,Z=sets();print('rock',len(E));out={}
    def put(n,q,by='by',B=400): out[n]=fit(q,by,B);print(f'{n:28s}',say(out[n]),flush=True)
    for n,q in Z.items(): put(n,q,None,200)
    put('thrown, all',pd.concat(Z.values()),None,200);p=E.technique=='painting';c=E.catalogue
    for n,q in {'ships':E[c=='bronze_age_ship'],'goats':E[c=='caprid'],'four-legged':E[c=='quadruped_other'],'people':E[c=='anthropomorph'],'people, painted':E[(c=='anthropomorph')&p],'people, not painted':E[(c=='anthropomorph')&~p],'painted':E[p],'painted, not people':E[p&(c!='anthropomorph')],'all rock':E}.items(): put(n,q)
    br=E.source.astype(str).str.contains('brandberg')
    put('people, no Brandberg',E[(c=='anthropomorph')&~br]);put('painted, no Brandberg',E[p&~br])
    for n,q in (('mammals',M[M.set.str.contains('mammal')]),('other animals',M[~M.set.str.contains('mammal|plant')]),('chairs',C)): put(n,q,None)
    put('sketches',S,'set')
    for n,q in (('people',E[c=='anthropomorph']),('painted',E[p]),('ships',E[c=='bronze_age_ship']),('goats',E[c=='caprid'])): print(n,'by limbs',' '.join(f"{k}:{fit(q[q.k_t33==k],'by',1)['w']:.2f}({int((q.k_t33==k).sum())})" for k in K))
    json.dump(out,open('work/openw.json','w'))
