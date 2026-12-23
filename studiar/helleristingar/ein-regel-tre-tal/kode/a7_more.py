"""More drawings that follow the count (al=.5), as thick as rock figures, 6 to 20 limbs drawn, read by the same program (work/crowd4.one4). One process, about 50 s."""
import sys,time,pickle;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from crowd4 import one4
from base import usable
b=int(sys.argv[1]);lim=float(sys.argv[2]) if len(sys.argv)>2 else 50.
D=pd.read_parquet('work/D.parquet',columns=['share','media_type','mclass','dup','k_t33','maxr']);K=D[usable(D)&~D.dup&D.k_t33.between(6,12)];T=K.maxr.to_numpy()
r=np.random.default_rng([77,b]);t0=time.time();R=[];n=0
KS=np.arange(8,21);p=np.array([10,11,12,12,11,10,9,7,6,5,4,2,1],float);p/=p.sum()
while time.time()-t0<lim:
    k=int(r.choice(KS,p=p));x=one4(.5,k,int(r.integers(1e9)),float(r.choice(T)));n+=1
    if x: R.append(x)
pickle.dump(R,open('work/more_%02d.pkl'%b,'wb'));print(b,len(R),'of',n,'%.0f s'%(time.time()-t0))
