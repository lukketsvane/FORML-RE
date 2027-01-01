"""One number for each kind of figure. The next limb goes anywhere, but a lone limb counts as w places, since a limb set there makes a new pair. w = 1 is the count.
Fitted to clear figures with 6 to 12 limbs; intervals from resampled places; is one weight enough for every number of limbs; how many of 100 figures are off, and how many by luck."""
import sys,json;sys.path.insert(0,'work')
from base import *
from trees import parse,moves
from joblib import Parallel,delayed
K=range(6,13);W=2.**np.arange(-8,8.01,.05)
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
CODE={k:forms(k,True) for k in range(4,13)};IX={k:{c:i for i,c in enumerate(CODE[k])} for k in CODE};PAIR={k:np.array([pairs(c) if k>4 else 2 for c in CODE[k]]) for k in CODE}
NEXT={k:[[(IX[k+1][t],PAIR[k+1][IX[k+1][t]]>PAIR[k][i]) for a,_,t in moves(c) if a=='edge'] for i,c in enumerate(CODE[k])] for k in range(4,12)}
def grow(w):
    """how common each form is, for every number of limbs, when a lone limb counts as w places"""
    P={4:np.ones(1)}
    for k in range(4,12):
        q=np.zeros(len(CODE[k+1]))
        for p,m in zip(P[k],NEXT[k]):
            g=np.array([w if new else 1. for _,new in m]);np.add.at(q,[t for t,_ in m],p*g/g.sum())
        P[k+1]=q
    return P
OFF=dict(zip(K,np.cumsum([0]+[len(CODE[k]) for k in K])));SL={k:slice(OFF[k],OFF[k]+len(CODE[k])) for k in K};N0=sum(len(CODE[k]) for k in K)
flat=lambda P:np.concatenate([P[k] for k in K]);T=np.stack([flat(grow(w)) for w in W]);LT=np.log(np.maximum(T,1e-300));ONE=int(np.argmin(abs(W-1)))
TILT=np.stack([np.concatenate([(lambda q:q/q.sum())(LAW[k]*w**(PAIR[k]-2.)) for k in K]) for w in W]);LTI=np.log(np.maximum(TILT,1e-300))
def long(w):
    """when the rule runs on: of 100 limbs, how many sit in pairs"""
    a,b,c=1-w,1+3*w,-2*w;return 100*(-c/b if abs(a)<1e-9 else (-b+np.sqrt(b*b-4*a*c))/(2*a))
def vec(q): v=np.zeros(N0);np.add.at(v,[OFF[k]+IX[k][c] for k,c in zip(q.k_t33.astype(int),q.cub_t33)],1);return v
def best(X,L=LT): return int(np.argmax(L@X))
def off(X,P): return 100*sum(.5*abs(X[SL[k]]-X[SL[k]].sum()*P[SL[k]]).sum() for k in K)/X.sum()
def throw(X,P,rng): return np.concatenate([rng.multinomial(int(X[SL[k]].sum()),P[SL[k]]/P[SL[k]].sum()) for k in K]).astype(float)
def kind(name,q,by,B=600,seed=7):
    q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].reset_index(drop=True)
    if len(q)<20: return name,None
    X=vec(q);i=best(X);rng=np.random.default_rng(seed);G=np.array([vec(q.iloc[j]) for j in q.groupby(by).indices.values()]) if by else None
    if by is None: G=np.zeros((len(q),N0));G[np.arange(len(q)),[OFF[k]+IX[k][c] for k,c in zip(q.k_t33.astype(int),q.cub_t33)]]=1
    b=[W[best(G[rng.integers(len(G),size=len(G))].sum(0))] for _ in range(B)];lo,hi=np.percentile(b,[2.5,97.5]);use=[k for k in K if X[SL[k]].sum()>=8]
    def one(X): i=best(X);return 2*sum((LT[:,SL[k]]@X[SL[k]]).max()-(LT[:,SL[k]]@X[SL[k]])[i] for k in use)
    lr=one(X);thr=[throw(X,T[i],rng) for _ in range(300)];six=X[SL[6]];three=int(six[PAIR[6]==3].sum());j=best(X,LTI)
    return name,dict(n=len(q),w=float(W[i]),lo=float(lo),hi=float(hi),long=float(long(W[i])),long_lo=float(long(lo)),long_hi=float(long(hi)),off=off(X,T[i]),luck=float(np.mean([off(x,T[i]) for x in thr])),off_count=off(X,T[ONE]),gain=float(LT[i]@X-LT[ONE]@X),each={k:float(W[np.argmax(LT[:,SL[k]]@X[SL[k]])]) for k in use},steady=float(np.mean([one(x)>=lr for x in thr])),six=int(six.sum()),three=three,
        tilt=float(W[j]),tilt_gain=float(LTI[j]@X-LT[ONE]@X),tilt_off=off(X,TILT[j]),pairs={k:float((X[SL[k]]*PAIR[k]).sum()/X[SL[k]].sum()) for k in use},limbs={k:int(X[SL[k]].sum()) for k in K},boot=np.round(b,3).tolist())
def jobs():
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();s=E.source.astype(str);E['by']=s+'|'+E.site.astype(str);br=s.str.contains('brandberg');m=lambda c:E[E.mclass==c];g=lambda p:E[(E.mclass=='caprid')&s.str.contains(p)]
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8];S=pd.read_parquet('work/o_sketch_open.parquet');S=S[S.share>=.8]
    return [('all',E,'by'),('ships',m('bronze_age_ship'),'by'),('goats',m('caprid'),'by'),('Syunik',g('^armenia-syunik$'),'by'),('Geghama',g('geghama'),'by'),('Indus',g('manp|hodar|thalpan|indus'),'by'),('Altai',g('altai|kalbak|kyzyl'),'by'),('four-legged',m('quadruped_other'),'by'),('geometric',m('geometric'),'by'),('painted',E[E.technique=='painting'],'by'),('painted elsewhere',E[(E.technique=='painting')&~br],'by'),('people',m('anthropomorph'),'by'),('people elsewhere',E[(E.mclass=='anthropomorph')&~br],'by'),('other animals',M[~M.set.str.contains('mammal|plant')],None),('mammals',M[M.set.str.contains('mammal')],None),('chairs',pd.read_parquet('work/o_chairs_open.parquet'),None),('sketches',S,'set')]
if __name__=='__main__':
    print('w = 1 is the count, largest error',max(abs(grow(1.)[k]-LAW[k]).max() for k in K));R={}
    for n,r in Parallel(2)(delayed(kind)(*j) for j in jobs()):
        if r: R[n]=r;print(f"{n:18s} n {r['n']:5d} | w {r['w']:.2f} [{r['lo']:.2f} {r['hi']:.2f}] | long run {r['long']:.0f} [{r['long_lo']:.0f} {r['long_hi']:.0f}] | off {r['off']:.1f} (luck {r['luck']:.1f}), by the count {r['off_count']:.1f} | one weight for all limbs: {r['steady']:.2f} | {' '.join(f'{k}:{v:.2f}' for k,v in r['each'].items())} | six {r['three']} of {r['six']} | equation {r['tilt']:.2f}, gain {r['tilt_gain']:.1f} against {r['gain']:.1f}, off {r['tilt_off']:.1f}",flush=True)
    json.dump(R,open('work/weight.json','w'))
