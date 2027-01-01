"""Core of the analysis: enumerated forms, the counting law, scores."""
import sys;sys.path.insert(0,'work')
import numpy as np
from math import factorial,lgamma
from functools import lru_cache
from trees import parse,moves
from form import canon,depth
from law import aut
LINE='(())'
@lru_cache(None)
def forms(k,cubic=False):
    """Every form with k tips, commonest expected first. cubic: only triple junctions (a generic skeleton)."""
    if k==2: return (LINE,)
    S={t for c in forms(k-1,cubic) for a,_,t in moves(c) if a=='edge' or not cubic}
    return tuple(sorted(S,key=lambda c:(aut(c),c)))
@lru_cache(None)
def index(k,cubic=False): return {c:i for i,c in enumerate(forms(k,cubic))}
@lru_cache(None)
def feats(k,cubic=False):
    """columns: ln|Aut|, J (joint steps), number of axes needed (depth)"""
    o=[]
    for c in forms(k,cubic):
        A=parse(c);o.append((np.log(aut(c)),sum(len(v)-3 for v in A.values() if len(v)>2),depth(A)))
    return np.array(o,float)
def law(k,y=1.,cubic=False,a=1.):
    """P(T) proportional to y^J * |Aut T|^-a. a=1: every growth history equally likely."""
    F=feats(k,cubic);l=-a*F[:,0]+(0 if cubic else F[:,1]*np.log(max(y,1e-12)));l-=l.max();p=np.exp(l);return p/p.sum()
def tally(codes,ks,lo,hi,cubic=False,w=None):
    codes=np.asarray(codes,object);ks=np.asarray(ks);w=np.ones(len(ks)) if w is None else np.asarray(w,float);O={}
    for k in range(lo,hi+1):
        o=np.zeros(len(forms(k,cubic)));ix=index(k,cubic);m=ks==k
        for c,q in zip(codes[m],w[m]):
            j=ix.get(c)
            if j is not None: o[j]+=q
        O[k]=o
    return O
def loglik(O,P): return sum(float((o*np.log(np.maximum(P[k],1e-300))).sum()) for k,o in O.items())
def explained(O,P):
    """0: all forms equally common. 1: the observed shares themselves, corrected for the number of free shares."""
    s=u=0
    for k,o in O.items():
        n=o.sum()
        if n<=0: continue
        p=o[o>0];s+=(p*np.log(p/n)).sum()-(min((o>0).sum()+1,len(o))-1)/2;u-=n*np.log(len(o))
    return (loglik(O,P)-u)/(s-u)
def misplaced(O,P):
    """Smallest share of figures that would have to change form to fit P (total variation, tip counts kept)."""
    n=sum(o.sum() for o in O.values());return sum(abs(o-o.sum()*P[k]).sum()/2 for k,o in O.items() if o.sum())/n
def sampling(O,P,rng,B=200):
    """Misplaced share expected from sampling alone if P were true."""
    return np.array([misplaced({k:rng.multinomial(int(round(o.sum())),P[k]).astype(float) for k,o in O.items() if o.sum()>=1},P) for _ in range(B)])
def corr(O,P,least=1):
    x=[];y=[]
    for k,o in O.items():
        m=(o>0)&(P[k]*o.sum()>=least) if least else o>0;x+=list(np.log(P[k][m]));y+=list(np.log(o[m]/o.sum()))
    return float(np.corrcoef(x,y)[0,1]),len(x)
def fit1(f,lo,hi,n=60):
    """golden-section maximum of a unimodal function"""
    g=(5**.5-1)/2;a,b=lo,hi;c,d=b-g*(b-a),a+g*(b-a);fc,fd=f(c),f(d)
    for _ in range(n):
        if fc>fd: b,d,fd=d,c,fc;c=b-g*(b-a);fc=f(c)
        else: a,c,fc=c,d,fd;d=a+g*(b-a);fd=f(d)
    return (a+b)/2
def cluster(N,E,lam,floor=4.):
    """Junctions within one maximal disc (lam times its radius) read as one joint."""
    X={int(r[0]):r[1:] for r in N};deg={}
    for u,v,_ in E: deg[int(u)]=deg.get(int(u),0)+1;deg[int(v)]=deg.get(int(v),0)+1
    of={u:u for u in deg if deg[u]>2};cl={u:[u] for u in of}
    if lam>0:
        for u,v,L in sorted(((int(a),int(b),float(l)) for a,b,l in E if int(a) in of and int(b) in of),key=lambda t:t[2]):
            a,b=of[u],of[v]
            if a==b: continue
            m=cl[a]+cl[b];lim=max(floor,lam*max(X[x][2] for x in m))
            if L<=lim and max(np.hypot(X[x][0]-X[z][0],X[x][1]-X[z][1]) for x in m for z in m)<=lim:
                for x in cl[b]: of[x]=a
                cl[a]=m;del cl[b]
    return of
def code(N,E,lam,floor=4.):
    of=cluster(N,E,lam,floor) if lam else {};A={}
    for u,v,_ in E:
        a,b=of.get(int(u),int(u)),of.get(int(v),int(v))
        if a!=b: A.setdefault(a,[]).append(b);A.setdefault(b,[]).append(a)
    return canon(A) if A else '.'
if __name__=='__main__':
    for k in range(4,14): print(k,'cubic',len(forms(k,True)),'ways',int(sum(factorial(k)//aut(c) for c in forms(k,True))),'(2k-5)!!',int(np.prod(np.arange(1,2*k-4,2))),'one axis expected',round(law(k,cubic=True)[feats(k,True)[:,2]<=1].sum(),4))
