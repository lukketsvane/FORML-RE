"""Chairs, read like the carvings. The photographs are cut out on white; everything not joined to the white border is chair."""
import sys,glob,os,json;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from others import fitbox
SRC=os.environ.get('STOLAR_NN','/home/user/FORML-RE/figures/stolar-nn');BOX=(44,656,44,656);WHITE=246
def silhouette(f):
    """black shape at 512 px, share of the largest piece, and whether it touches the edge of the photograph"""
    im=cv2.imread(f)[BOX[0]:BOX[1],BOX[2]:BOX[3]];w=(im.min(2)>=WHITE).astype(np.uint8);p=np.pad(w,1,constant_values=1);n,l=cv2.connectedComponents(p,connectivity=4);m=(l!=l[0,0])[1:-1,1:-1]
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8));n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    if n<2: return None
    a=s[1:,4];j=1+int(a.argmax());b=l==j;edge=float(np.r_[b[0],b[-1],b[:,0],b[:,-1]].mean());return fitbox(b),float(a.max()/a.sum()),edge
if __name__=='__main__':
    import random
    F=sorted(glob.glob(SRC+'/*.png'));random.seed(7);Q=random.sample(F,60);S=np.full((6*170,20*2*85,3),255,np.uint8);k=0
    for j,f in enumerate(Q):
        r=silhouette(f)
        if r is None: print('empty',f);continue
        b,s,e=r;c=cv2.resize(cv2.imread(f)[44:656,44:656],(165,165));d=cv2.resize((1-b)*255,(165,165),interpolation=cv2.INTER_AREA);x=(j%10)*340 if False else None
        if s<.8 or e>.02: print(os.path.basename(f),'largest piece',round(s,2),'edge',round(e,3))
        r0,c0=(j//10)*170,(j%10)*340
        if c0+335<=S.shape[1]: S[r0:r0+165,c0:c0+165]=c;S[r0:r0+165,c0+168:c0+333]=d[...,None]
    cv2.imwrite('work/chairs_sil.png',S)
