"""Keeps, for every ship that is well read on half 0, how to turn it level, and its strokes as pieces cut from the straightened ship."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from read2 import *
from stats import good
also_atlas();t=good(pd.read_pickle('deep/ships/t0.pkl'));L=limbs();G=dict(list(L[L.id.isin(set(t.id))].groupby('id')));o={}
for f in t.id:
    r=strokes(f,G[f],full=True)
    if r is None: continue
    w=r['w_'][r['j']:];K=[]
    if 10<=r['n']<=14:
        lab=cv2.connectedComponents(w.astype(np.uint8),connectivity=8)[1]
        for c,wd in zip(r['c'],r['w']):
            a=int(round((c+.01-wd/2)*Z));b=int(round((c+.01+wd/2)*Z));l=lab[0,max(a,0):b];l=l[l>0]
            if not len(l): continue
            q=cv2.findContours((lab==l[0]).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];q=max(q,key=len)[:,0,:].astype(float);K.append((q-[(a+b)/2,0])/Z)
    o[f]=dict(nv=r['nv'],n=r['n'],L=r['L'],c=r['c'],w=r['w'],K=K)
pd.to_pickle(o,'deep/ships/turn0.pkl');print(len(o),len(t))
