"""The wheels as deep/rings/fig_wheels_black.py draws them, but where the rim is broken its gaps are closed before the spokes are looked for, so that the spokes of a broken wheel are black too. Writes g12/new/wheels.pdf."""
import sys,os;sys.path[:0]=['deep/rings','work'];sys.argv=['fig']
import fig_wheels_black as F
from fig_wheels_black import *
N0=dict(zip(F.v.id,F.v.n));now={};cut0=F.cutw
def cutw(i): now['i']=i;return cut0(i)
def cross(P,px=700):
    s=px;f=lambda p:np.round((p*[1,-1]+.52)*s*16).astype(np.int32);n=int(1.04*s)+2;acc=np.zeros((n,n),np.int32)
    for p in P: a=np.zeros((n,n),np.uint8);cv2.fillPoly(a,[f(p)],1,shift=4);acc+=a.astype(np.int32)*(1 if area(p)>0 else -1)
    m=(acc!=0).astype(np.uint8);want=N0[now['i']];best=None
    def holes(q): C,h=cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [c for c,z in zip(C,h[0]) if z[3]>=0 and cv2.contourArea(c)>.004*n*n]
    H=holes(m)
    if len(H)<want:
        for e in range(11,152,10):
            G=holes(cv2.morphologyEx(np.pad(m,80),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(e,e)))[80:-80,80:-80].copy())
            if len(G)>=want: print(now['i'],'has',want,'spokes,',len(H),'holes, and',len(G),'when gaps of',e,'are closed');H=G;break
        else: print(now['i'],'has',want,'spokes and',len(H),'holes')
    if len(H)<2: return []
    k=np.zeros_like(m);cv2.fillPoly(k,[cv2.convexHull(np.vstack(H))],1);k=cv2.dilate(k,np.ones((3,3),np.uint8));C,_=cv2.findContours(m&k,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [(c[:,0]/s-.52)*[1,-1] for c in C if cv2.contourArea(c)>12]
if __name__=='__main__':
    F.cutw,F.cross=cutw,cross;old=os.path.getmtime('deep/rings/figs/wheels_black.pdf') if os.path.exists('deep/rings/figs/wheels_black.pdf') else None;keep=open('deep/rings/figs/wheels_black.pdf','rb').read() if old else None
    F.wheels();os.replace('deep/rings/figs/wheels_black.pdf','g12/new/wheels.pdf')
    if keep: open('deep/rings/figs/wheels_black.pdf','wb').write(keep)
    print('no spokes found in',len(F.NONE),os.path.getsize('g12/new/wheels.pdf')//1000,'kB')
