"""The other way: outlines of real mammals and of chairs. The line of the count (whole) and the line of a pair's own weight (dotted)."""
import sys;sys.path[:0]=['work','v11']
import coast
from coast import *
from coasts import panels,told
import cv2
from weight import vec,best,W as WG,CODE,IX,LT
from fig_ruler import chair
def beast(key):
    im=cv2.imread(f'ext/phylopic/{key}.png',cv2.IMREAD_UNCHANGED);m=(im[...,-1] if im.ndim==3 else 255-im)>127;h,w=m.shape;z=900/max(h,w);m=cv2.resize(m.astype(np.uint8)*255,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)>127;return [np.c_[c[:,0,0],-c[:,0,1]].astype(float) for c in cv2.findContours(np.pad(m.astype(np.uint8),4),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0] if len(c)>30]
def one(C): X=np.vstack(C);lo,hi=X.min(0),X.max(0);s=(hi-lo).max();return [(c-(lo+hi)/2)/s for c in C]
clear=lambda q:q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].copy()
M=pd.read_parquet('work/o_organisms_open.parquet');M=clear(M[(M.share>=.8)&M.set.str.contains('mammal')]);M['id']='m'+M.key.astype(str);C=clear(pd.read_parquet('work/o_chairs_open.parquet'));C['id']='c'+C.id.astype(str)
for q in (M,C): q['k']=q.k_t33;q['pairs']=[int(PAIR[k][IX[k][c]]) for k,c in zip(q.k,q.cub_t33)]
for f in M.id: coast._L[f]=one(beast(f[1:]))
for f in C.id: coast._L[f]=one([c for c in chair(f[1:])])
if __name__=='__main__':
    w=lambda q:float(WG[best(vec(q))])
    for n,q in (('mammals',M),('chairs',C)): L=LT@vec(q);ok=WG[L>L.max()-1.92];print(n,len(q),round(w(q),2),(round(ok.min(),2),round(ok.max(),2)),told(q),{k:(int((q[q.k==k].pairs==2).sum()),int((q[q.k==k].pairs>2).sum())) for k in K})
    B={6:36,7:16,8:13,9:9,10:9}
    panels('kind_real',[('Real mammals',M,1.5,weighed(w(M)),told(M)),('Chairs',C,.8,weighed(w(C)),told(C))],'l',BAND=B,GAP=1.,SEP=9.)
