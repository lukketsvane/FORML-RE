"""The sixth limb. A figure with five limbs has seven stretches; on one of them, the middle limb, a sixth limb makes three pairs, on the other six it keeps one axis. Where does the hand put it? All drawings 1-180, form read before and after every stroke."""
import sys,json,pickle;sys.path.insert(0,'work')
import numpy as np
from choice import sketches,S
from others import strokes,tree
from cubic import cubic
from core import code
from form import canon
from joblib import Parallel,delayed
def follow(word,d,key):
    F=np.vstack([np.c_[s[0],s[1]] for s in d]).astype(float);prev=None;out=[]
    for j in range(1,len(d)+1):
        try: N,E,share=tree(strokes(d[:j],frame=F))
        except Exception: prev=None;continue
        if len(E)==0 or share<.98: prev=None;continue
        A,split=cubic(N,E,np.random.default_rng(j));T=[u for u in A if len(A[u])==1];k=len(T);X={int(r[0]):r[1:3] for r in N};P=np.array([X[u] for u in T]);c=canon(A);cl=(code(N,E,1.)==c,code(N,E,1.5)==c)
        if prev is not None and k==prev[0]+1 and prev[0]>=5:
            D=np.hypot(*(prev[1][:,None]-P[None]).transpose(2,0,1));near=D.argmin(1)
            if D.min(1).max()<.06*S and len(set(near))==prev[0]: out.append((key,word,j,prev[0],prev[2],c,split,*cl))
        prev=(k,P,c)
    return out
if __name__=='__main__':
    import pandas as pd
    A=pd.concat([pd.read_pickle(f'work/o_clear{i}.pkl') for i in (0,1,2)]);K=set(A[A.k>=5].key);R=sum(Parallel(int(sys.argv[1]),batch_size=10)(delayed(follow)(w,d,q) for w,d,q in sketches(180) if q in K),[]);pickle.dump(R,open('work/o_sixth.pkl','wb'));print(len(K),'drawings',len(R),'steps')
