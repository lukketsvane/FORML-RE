"""As choice.py, and for each step: is any joint in doubt afterwards, and how far from the last joint did the limb land.
Every new limb is a choice among the 2k-3 stretches of the figure as it stood. Record them all: length, inner or limb, beside the last limb, the last limb itself."""
import sys,pickle;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from others import strokes,tree,sketches,S
from cubic import cubic,reading
from core import code
from form import canon
from joblib import Parallel,delayed
def follow(word,d,key):
    F=np.vstack([np.c_[s[0],s[1]] for s in d]).astype(float);prev=None;last=None;was=[];out=[]
    for j in range(1,len(d)+1):
        try: N,E,share=tree(strokes(d[:j],frame=F))
        except Exception: prev=None;last=None;was=[];continue
        if len(E)==0 or share<.98: prev=None;last=None;was=[];continue
        A,split=cubic(N,E,np.random.default_rng(j));X={int(r[0]):r[1:3] for r in N};T=[u for u in A if len(A[u])==1];k=len(T);P=np.array([X[u] for u in T]);new=None
        if prev is not None and k==prev[0]+1 and prev[0]>=3:
            D=np.hypot(*(prev[1][:,None]-P[None]).transpose(2,0,1));near=D.argmin(1)
            if D.min(1).max()<.06*S and len(set(near))==prev[0]:
                t=T[(set(range(k))-set(near)).pop()];q=A[t][0];new=X[t]
                if split==0 and len(E)==2*k-3:
                    G={u:{} for u in A}
                    for a,b,l in E: G[int(a)][int(b)]=float(l)/S;G[int(b)][int(a)]=float(l)/S
                    a,b=[v for v in G[q] if v!=t];la,lb=G[a][q],G[b][q];L=G[a].pop(q)+G[b].pop(q);G[a][b]=L;G[b][a]=L;ln=G[q][t];del G[q],G[t];s=js=None
                    if last is not None: s=[u for u in G if len(G[u])==1][int(np.argmin([np.hypot(*(X[u]-last)) for u in G if len(G[u])==1]))];js=next(iter(G[s]))
                    tp=[u for u in G if len(G[u])==1];lag=[]
                    for p in reversed(was): u=tp[int(np.argmin([np.hypot(*(X[v]-p)) for v in tp]))];ju=next(iter(G[u]));lag.append((int(ju in(a,b) and u not in(a,b)),int(u in(a,b))))
                    R=[(l,int(len(G[u])>1 and len(G[v])>1),int(js is not None and js in(u,v) and s not in(u,v)),int(s is not None and s in(u,v)),int({u,v}=={a,b})) for u in G for v,l in G[u].items() if u<v];v=X[t]-X[q]
                    w=X[s]-X[js] if s is not None and js in X else (np.nan,np.nan);out.append((key,word,j,len(d),k-1,int(last is not None),ln,float(np.arctan2(v[1],v[0])),float(np.hypot(*w))/S,float(np.arctan2(w[1],w[0])),R,lag,int(code(N,E,1.)==canon(A)),int(code(N,E,1.5)==canon(A)),(la if js==a else lb if js==b else np.nan) if js is not None else np.nan,min(la if len(G[a])>1 else 9.,lb if len(G[b])>1 else 9.)))
        last=new;was=was+[new] if new is not None else [];prev=(k,P)
    return out
COL=['key','word','j','n','k','known','len','dir','len0','dir0','R','lag','clear10','clear15','from_last','nearest']
def run(recs,pr=4): return pd.DataFrame(sum(Parallel(pr,batch_size=10)(delayed(follow)(*r) for r in recs),[]),columns=COL)
def design(H,cols):
    """rows of the choice sets: features by name"""
    X=[];g=[];y=[]
    for i,R in enumerate(H.R): X+=R;g+=[i]*len(R)
    X=np.array(X,float);f=dict(length=np.log(np.maximum(X[:,0],.004)),inner=X[:,1],beside=X[:,2],on=X[:,3]);return np.c_[tuple(f[c] for c in cols)],np.array(g),X[:,4]
def logit(X,g,y,it=60):
    """conditional logit by Newton. returns estimates, log-likelihood, covariance"""
    n=g.max()+1;b=np.zeros(X.shape[1])
    for _ in range(it):
        e=X@b;m=np.full(n,-np.inf);np.maximum.at(m,g,e);w=np.exp(e-m[g]);z=np.bincount(g,w,n);p=w/z[g];xb=np.stack([np.bincount(g,p*X[:,j],n) for j in range(X.shape[1])],1);D=X-xb[g];G=(D*y[:,None]).sum(0);I=(D*p[:,None]).T@D;s=np.linalg.solve(I+1e-9*np.eye(len(b)),G);b=b+np.clip(s,-1,1)
        if abs(s).max()<1e-8: break
    e=X@b;m=np.full(n,-np.inf);np.maximum.at(m,g,e);z=np.bincount(g,np.exp(e-m[g]),n);return b,float((y*(e-m[g]-np.log(z[g]))).sum()),np.linalg.inv(I)
if __name__=='__main__':
    lo,hi,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];T=pd.read_parquet(sys.argv[4]);K=set(T[(T.k>=5)&(T.share>=.98)].key);H=run([(w,d,q) for w,d,q in sketches(hi-lo,lo) if q in K and len(d)>=3]);H.to_pickle(out);print(len(H),'steps',H.key.nunique(),'sketches')
