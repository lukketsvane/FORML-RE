"""every limb and every line on its own in the large set: length, width and bends (60 degrees).   python length.py PART PARTS"""
import sys,time;S=__file__.rsplit('/',2)[0]+'/';p,n=int(sys.argv[1]),int(sys.argv[2]);sys.argv=sys.argv[:1]
from lib import *
import cv2
out=[];t0=time.time()
for i in sorted(W)[p::n]:
    Z=read(mask(i),X=60.)
    if Z.get('why')!='ok' or not Z['E']: continue
    dt=cv2.distanceTransform(Z['cl'],cv2.DIST_L2,5);H,Wd=dt.shape;A=Z['A']
    for (u,v,B),q in zip(Z['E'],Z['path']):
        q=np.asarray(q,float);fu,fv=len(A[u])==1,len(A[v])==1
        if not(fu or fv): continue
        r=dt[np.clip(q[:,1].round().astype(int),0,H-1),np.clip(q[:,0].round().astype(int),0,Wd-1)];out.append((i,'lone' if fu and fv else 'limb',np.hypot(*np.diff(q,axis=0).T).sum(),2*np.median(r),len(B)))
pd.DataFrame(out,columns=['row','kind','len','w','b']).to_pickle(S+f'tal/length_{p}.pkl');print(p,len(out),'%.0f s'%(time.time()-t0))
