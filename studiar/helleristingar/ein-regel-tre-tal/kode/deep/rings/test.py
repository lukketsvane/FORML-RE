"""test.py 0|1 : rings in rings and wheels, one half of the rocks. Writes nothing."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/rings')
import numpy as np,cv2,time;cv2.setNumThreads(1)
from lib import *
from read import raster,nest
from nests import nests,orders
from wheel import wheel
def run(HALF,verbose=False):
    d=everything();d=d[mine(d)&(d.half2==HALF)&~(d.holes==0)].set_index('id');also_atlas();T=paths();N=[];Wh=[];rk=d.rock.to_dict()
    for i in d.index:
        P=[p for s in T[i][1:] for p in polys(s)]
        if len(P)<3: continue
        im=raster(P)
        if im is None: continue
        C,H=cv2.findContours(im,cv2.RETR_TREE,cv2.CHAIN_APPROX_SIMPLE);H=H[0];A=np.array([cv2.contourArea(c) for c in C]);par=H[:,3];dep=np.zeros(len(C),int)
        for j in range(len(C)):
            k=par[j]
            while k>=0: dep[j]+=1;k=par[k]
        inside=(dep>0)&(dep%2==0)&(A>=90);hole=(dep%2==1)&(A>=130)
        if inside.sum()>=2 and hole.any():
            n,_=nest(im);g=pd.DataFrame(n,columns=['node','par','ink','area','inr','x','y','w','h']);g['id']=i;q=nests(g)
            for t in (q.itertuples() if len(q) else []):
                if t.n<3 or t.maxf>1: continue
                E,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);b=min(E,key=lambda c:sum(abs(u-v) for u,v in zip(cv2.boundingRect(c),(t.x,t.y,t.w,t.h))));w,h=cv2.minAreaRect(b)[1]
                if cv2.contourArea(b)>=.9*cv2.contourArea(cv2.convexHull(b)) and min(w,h)>=.4*max(w,h): N.append((i,rk[i],t.n,t.kind,t.code,t.x,t.y,t.w,t.h))
        b=int(np.argmax(np.where(dep==0,A,0)))
        if ((par==b)&(A>=130)).sum()>=2 and A[b]>=.86*cv2.contourArea(cv2.convexHull(C[b])):
            w=wheel(im)
            if w and w['agree']>=4 and w['drift']<.12 and w['fields']==w['n']: Wh.append((i,rk[i],w['n'],d.country[i]))
    return pd.DataFrame(N,columns=['id','rock','n','kind','code','x','y','w','h']),pd.DataFrame(Wh,columns=['id','rock','n','country'])
if __name__=='__main__':
    h=int(sys.argv[1]);t=time.time();N,W=run(h);a=N[N.n>=4];say=lambda ok:'held' if ok else 'fell'
    b=(a.kind=='both').mean();c=np.mean([orders(n)[2] for n in a.n]);print(f'1. round nests with four closed figures or more: {len(a)} on {a.rock.nunique()} rocks, line {(a.kind=="line").sum()}, side {(a.kind=="side").sum()}, both {(a.kind=="both").sum()}; share both {b:.2f}, the count {c:.2f}; foretold at most .20:',say(b<=.20))
    z=N[N.n==3];l=(z.kind=='line').mean();print(f'2. round nests with three: {len(z)}, line {(z.kind=="line").sum()}, side {(z.kind=="side").sum()}; share line {l:.2f}, the count .50; foretold .33 to .67:',say(.33<=l<=.67))
    v=W[W.n>=3];f,th=(v.n==4).mean(),(v.n==3).mean();print(f'3. clean wheels with three spokes or more: {len(v)}, by spokes {v.n.value_counts().sort_index().to_dict()}; share with four {f:.2f}, with three {th:.2f}; foretold at least .60 and at most .10:',say(f>=.60 and th<=.10));print(f'(wheels with one line across: {(W.n==2).sum()}; {time.time()-t:.0f} s)')
