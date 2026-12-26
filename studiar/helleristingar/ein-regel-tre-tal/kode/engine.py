"""Independent engine: all three-branched trees with k limbs, grown from my own code, with every rule needed.
Only the canonical names (forms/index) are borrowed, so that the tables can be read; every probability is rebuilt here."""
import sys,os;sys.path.insert(0,'work')
import numpy as np
from functools import lru_cache
from collections import defaultdict
from math import factorial
from core import forms,index
from form import canon
KK=list(range(6,13))
def adj(code):
    """own reader of the bracket code: every '(' is a node, hung on the bracket that is open around it"""
    A=defaultdict(list);st=[];n=0
    for ch in code:
        if ch=='(':
            if st: A[st[-1]].append(n);A[n].append(st[-1])
            else: A[n]
            st.append(n);n+=1
        else: st.pop()
    return dict(A)
def kinds(A):
    """edges of a tree sorted in: lone limbs, limbs in a pair, body stretches"""
    tip={u for u in A if len(A[u])==1};out=[]
    for u in A:
        for v in A[u]:
            if u<v:
                if u in tip or v in tip:
                    t,j=(u,v) if u in tip else (v,u);m=sum(x in tip for x in A[j]);out.append((u,v,'lone' if m==1 else 'pair'))
                else: out.append((u,v,'body'))
    return out
def pairs(A):
    tip={u for u in A if len(A[u])==1};return sum(1 for u in A if len(A[u])==3 and sum(x in tip for x in A[u])==2)
def split(A,u,v):
    B={x:list(y) for x,y in A.items()};n=max(B)+1;B[u][B[u].index(v)]=n;B[v][B[v].index(u)]=n;B[n]=[u,v,n+1];B[n+1]=[n];return B
@lru_cache(None)
def step(k):
    F=forms(k,True);ix=index(k+1,True);S={x:np.zeros((len(F),len(ix))) for x in ('lone','pair','body')}
    for i,c in enumerate(F):
        A=adj(c)
        for u,v,t in kinds(A): S[t][i,ix[canon(split(A,u,v))]]+=1
    return S
@lru_cache(None)
def npairs(k): return np.array([pairs(adj(c)) for c in forms(k,True)])
def law(w,hi=12):
    """new pair weighs w, all else 1. w may be an array: returns k -> (len(w), forms)"""
    w=np.atleast_1d(np.asarray(w,float));P={4:np.ones((len(w),1))}
    for k in range(4,hi):
        S=step(k);L=S['lone'].sum(1);R=S['pair'].sum(1)+S['body'].sum(1);Q=P[k]/(w[:,None]*L+R)
        P[k+1]=(Q*w[:,None])@S['lone']+Q@(S['pair']+S['body'])
    return P
def ford(a,hi=12):
    a=np.atleast_1d(np.asarray(a,float));P={4:np.ones((len(a),1))}
    for k in range(4,hi):
        S=step(k);lim=S['lone']+S['pair'];L=lim.sum(1);R=S['body'].sum(1);Q=P[k]/((1-a)[:,None]*L+a[:,None]*R)
        P[k+1]=(Q*(1-a)[:,None])@lim+(Q*a[:,None])@S['body']
    return P
COUNT={k:v[0] for k,v in law(1.,13).items()}
def equation(w,hi=12):
    lw=np.log(np.atleast_1d(np.asarray(w,float)));P={4:np.ones((len(lw),1))}
    for k in range(5,hi+1):
        l=np.log(COUNT[k])+lw[:,None]*npairs(k);l-=l.max(1,keepdims=True);p=np.exp(l);P[k]=p/p.sum(1,keepdims=True)
    return P
ROW={k:(npairs(k)==2).astype(float) for k in range(5,14)}
YULE={k:v[0] for k,v in ford(0.,13).items()}
SIZES=[len(forms(k,True)) for k in KK];OFF=np.cumsum([0]+SIZES);NF=OFF[-1]
SL={k:slice(OFF[i],OFF[i+1]) for i,k in enumerate(KK)}
KOF=np.concatenate([[k]*n for k,n in zip(KK,SIZES)])
def flat(P): return np.concatenate([np.atleast_2d(P[k]) for k in KK],1)        # (params, 80)
LG=np.linspace(np.log(1e-4),np.log(1e4),2401);AG=np.linspace(0,1,2001)
LOGLAW=np.log(np.maximum(flat(law(np.exp(LG))),1e-300))                       # (2401,80)
LOGEQ=np.log(np.maximum(flat(equation(np.exp(LG))),1e-300))
LOGFORD=np.log(np.maximum(flat(ford(AG)),1e-300))
LC=np.log(flat(COUNT)[0]);B3=np.stack([flat(YULE)[0],flat(COUNT)[0],flat(ROW)[0]])
FIX={c:SL[k].start+i for k in KK for c,i in index(k,True).items()}
def vec(codes,w=None): 
    o=np.zeros(NF)
    for j,c in enumerate(codes):
        i=FIX.get(c)
        if i is not None: o[i]+=1 if w is None else w[j]
    return o
def peak(L,G):
    """argmax over a grid, refined by a parabola; L (.., grid)"""
    L=np.atleast_2d(L);i=L.argmax(1);n=len(G);r=np.arange(len(L));m=(i>0)&(i<n-1);j=np.clip(i,1,n-2);a,b,c=L[r,j-1],L[r,j],L[r,j+1];d=a-2*b+c
    s=np.where(m&(d<0),.5*(a-c)/np.where(d<0,d,-1),0.);h=G[1]-G[0];x=G[i]+np.where(m,s,0.)*h;v=np.where(m,b-.25*(a-c)*s,L[r,i]);return x,v
def fitw(N):  x,v=peak(np.atleast_2d(N)@LOGLAW.T,LG);return np.exp(x),v
def fiteq(N): x,v=peak(np.atleast_2d(N)@LOGEQ.T,LG);return np.exp(x),v
def fitford(N): return peak(np.atleast_2d(N)@LOGFORD.T,AG)
def fitmix(o,it=4000,tol=1e-10):
    """two free shares of three rules: EM, then polish; concave, so one top"""
    use=o>0;n=o[use];P=B3[:,use];s=np.ones(3)/3;L=-1e300
    for _ in range(it):
        q=s@P;s2=s*(P@(n/q))/n.sum();l=float((n*np.log(np.maximum(s2@P,1e-300))).sum())
        if l-L<tol: s=s2;break
        L=l;s=s2
    # squeeze out shares that EM lets shrink only slowly
    best=(float((n*np.log(np.maximum(s@P,1e-300))).sum()),s)
    for drop in ((0,),(1,),(2,),(0,2),(0,1),(1,2)):
        t=s.copy();t[list(drop)]=0
        if t.sum()<=0: continue
        t/=t.sum()
        for _ in range(300):
            q=t@P
            if (q<=0).any(): break
            t=t*(P@(n/q))/n.sum()
        if (t@P>0).all():
            l=float((n*np.log(t@P)).sum())
            if l>best[0]: best=(l,t)
    return best[1],best[0]
def nk(o): return np.array([o[SL[k]].sum() for k in KK])
def expect(o,p): return np.concatenate([np.repeat(o[SL[k]].sum(),len(p[SL[k]])) for k in KK])*p
def off(o,p): return 100*np.abs(o-expect(o,p)).sum()/2/o.sum()
def wilson(x,n,z=1.959963984540054):
    if n==0: return (np.nan,)*3
    p=x/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return p,max(0,c-h),min(1,c+h)
if __name__=='__main__':
    print('forms',{k:len(forms(k,True)) for k in range(4,14)})
    # 1. the count from scratch: numbered trees, one by one, up to 9 limbs
    def grow_all(k):
        T=[({0:[1],1:[0]},2)]
        while T and T[0][1]<k:
            N=[]
            for A,t in T:
                for u,v,_ in kinds(A): N.append((split(A,u,v),t+1))
            T=N
        return T
    for k in range(5,9):
        T=grow_all(k);C=defaultdict(int)
        for A,_ in T: C[canon(A)]+=1
        q=np.array([C[c] for c in forms(k,True)],float);print(k,'numbered trees',len(T),'(2k-5)!!',int(np.prod(np.arange(1,2*k-4,2))),'max |share-COUNT|',np.abs(q/q.sum()-COUNT[k]).max())
    # 2. against k!/(|Aut|(2k-5)!!) as the paper states it
    from law import aut
    print('max |COUNT - k!/(Aut (2k-5)!!)|',max(np.abs(COUNT[k]-np.array([factorial(k)/aut(c)/np.prod(np.arange(1,2*k-4,2,dtype=float)) for c in forms(k,True)])).max() for k in range(5,14)))
    # 3. lone, pair, body are k-2c, 2c, k-3
    print('counts of stretches right:',all((step(k)['lone'].sum(1)==k-2*npairs(k)).all() and (step(k)['pair'].sum(1)==2*npairs(k)).all() and (step(k)['body'].sum(1)==k-3).all() for k in range(4,13)))
    print('a limb set on a lone limb always makes one new pair, elsewhere never:',all(((step(k)['lone']>0)<=(npairs(k+1)[None]==npairs(k)[:,None]+1)).all() and (((step(k)['pair']+step(k)['body'])>0)<=(npairs(k+1)[None]==npairs(k)[:,None])).all() for k in range(4,13)))
    # 4. w against a plain simulation of the rule
    r=np.random.default_rng(1)
    for w in (1/9,3.):
        P=law(w,9);C=defaultdict(int);n=4000
        for _ in range(n):
            A={0:[1],1:[0]}
            for k in range(2,9):
                E=kinds(A);q=np.array([w if t=='lone' and k>3 else 1. for *_,t in E]);u,v,_t=E[r.choice(len(E),p=q/q.sum())];A=split(A,u,v)
            C[canon(A)]+=1
        s=np.array([C[c] for c in forms(9,True)])/n;print('w',round(w,3),'k=9 simulated',s.round(3),'exact',P[9][0].round(3))
    # 5. six limbs: odds of three pairs against a row
    for w in (1/9,1,3,8.):
        p=law(w,7)[6][0];c=npairs(6);print('w',round(w,3),'odds three pairs : row at six',p[c==3].sum()/p[c==2].sum(),'w/6',w/6,'| equation',(lambda q:q[c==3].sum()/q[c==2].sum())(equation(w,7)[6][0]))
    print('sum to one',np.abs(np.exp(LOGLAW).sum(1)-7).max(),np.abs(np.exp(LOGEQ).sum(1)-7).max(),np.abs(np.exp(LOGFORD).sum(1)-7).max())
    # rows alone at w->0 and the largest number of pairs at w->inf
    p=law(1e-9)[12][0];print('w=0, k=12: share of rows',p[npairs(12)==2].sum());p=law(1e9)[12][0];print('w=inf, k=12: share by pairs',{int(c):round(float(p[npairs(12)==c].sum()),4) for c in sorted(set(npairs(12)))})
