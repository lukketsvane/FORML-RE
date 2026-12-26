"""Replay the growth of every drawing in crowd4 and keep, for every new limb, what sort of stretch it was set on: inner, lone limb, or limb in a pair."""
import sys,time,os;sys.path.insert(0,'work')
import numpy as np,pickle
from crowd3 import Known
from crowd import W as WL
J=pickle.load(open('work/jobs.pkl','rb'));R=pickle.load(open('work/crowd4.pkl','rb'));P='work/hist.pkl';H=pickle.load(open(P,'rb')) if os.path.exists(P) else {}
def kind(G,j):
    d={}
    for u,v in G: d[u]=d.get(u,0)+1;d[v]=d.get(v,0)+1
    tips=lambda q:sum(1 for a,b in G if q in (a,b) and d[b if a==q else a]==1)
    def of(e):
        a,b=e
        if d[a]>1 and d[b]>1: return 0
        q=a if d[a]>1 else b
        return 2 if tips(q)>=2 else 1
    return of(G[j]),sum(of(e)==1 for e in G)
t0=time.time();bad=0
for i in range(len(J)):
    if i in H: continue
    al,k,seed,t2=J[i]
    for t in range(40):
        f=Known(np.random.default_rng([seed,t]),al);f.B=max(WL,2*t2*1.12);h=[];good=True
        for _ in range(k-2):
            G=list(f.G)
            if not f.add(): good=False;break
            if len(G)>1: gone=(set(G)-set(f.G)).pop();h.append(kind(G,G.index(gone)))
        if good: break
    bad+=f.true()!=R[i][2];H[i]=h
pickle.dump(H,open(P,'wb'));print(len(H),'of',len(J),'wrong',bad,'time',round(time.time()-t0,1))
