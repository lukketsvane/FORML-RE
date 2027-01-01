"""Can the growth of the drawings in crowd4 be repeated from their seeds, so that the order of the limbs is known too?"""
import sys,time;sys.path.insert(0,'work')
import numpy as np,pandas as pd,pickle
from crowd3 import Known
from crowd import W as WL
R=pickle.load(open('work/crowd4.pkl','rb'));AL=(.0,.2,.35,.5,.65,.8,.9,1.);n=3000
from base import usable
D=pd.read_parquet('work/D.parquet');K=D[usable(D)&~D.dup&D.k_t33.between(6,12)];T=K.maxr.to_numpy();r=np.random.default_rng(14);J=[(al,int(k),int(r.integers(1e9)),float(t)) for al in AL for k,t in zip(r.choice([5,6,7,8,9,10,11,12],n,p=[.10,.24,.20,.16,.12,.08,.06,.04]),r.choice(T,n))]
same=np.mean([a[1]==b[1] and abs(a[3]-b[9])<1e-12 for a,b in zip(J,R)]);print(len(T),'the same limbs and thickness as in crowd4',same);assert len(J)==len(R) and same==1
pickle.dump(J,open('work/jobs.pkl','wb'))
t0=time.time();c0=time.process_time();ok=0;N=60
for a,b in list(zip(J,R))[9000:9000+N]:
    al,k,seed,t2=a
    for t in range(40):
        f=Known(np.random.default_rng([seed,t]),al);f.B=max(WL,2*t2*1.12)
        if all(f.add() for _ in range(k-2)): break
    ok+=f.true()==b[2]
print('growth repeated',ok,'of',N,'wall',round(time.time()-t0,1),'cpu',round(time.process_time()-c0,1))
