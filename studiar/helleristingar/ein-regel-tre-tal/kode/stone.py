"""Growth on the stone: old and new outline of 24 reworked figures in one frame."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,cv2
from skel2 import Tree,fillholes,EL
R=json.load(open('work/rework.json'));N=1100
def fill(P,lo,s,o):
    im=np.zeros((N,N),np.uint8);cv2.fillPoly(im,[np.round(((np.array(p)-lo)*s+o)*16).astype(np.int32) for p in P],1,shift=4);return im
def pair(r,pad=40):
    X=np.vstack([np.array(p) for p in r['new']+r['old']]);lo=X.min(0);w=np.ptp(X,0);s=(N-2*pad)/w.max();o=(N-w*s)/2;return fill(r['old'],lo,s,o),fill(r['new'],lo,s,o),r['cm']/s   # masks, cm per px
def tree(m,tau=.033):
    f=cv2.morphologyEx(m,cv2.MORPH_CLOSE,EL(3));n,l,st,_=cv2.connectedComponentsWithStats(f,connectivity=8);f=(l==st[1:,4].argmax()+1).astype(np.uint8);f,_=fillholes(f);ys,xs=np.nonzero(f);t=Tree(f);t.prune(tau*max(np.ptp(ys),np.ptp(xs)),1.);return t,f
if __name__=='__main__':
    T=[]
    for i,r in enumerate(R):
        o,n,cm=pair(r);tol=max(2,int(round(.4/cm)));to,fo=tree(o);tn,fn=tree(n);ko=sum(to.deg(u)==1 for u in to.inc if to.inc[u]);kn=sum(tn.deg(u)==1 for u in tn.inc if tn.inc[u])
        d=((n==1)&(cv2.dilate(o,EL(tol))==0)).astype(np.uint8);c,l,st,_=cv2.connectedComponentsWithStats(d,connectivity=8);add=[]
        for j in range(1,c):
            a=st[j,4]*cm*cm
            if a<1.5: continue
            q=(l==j).astype(np.uint8);touch=cv2.dilate(q,EL(tol+3))&o;L=max(st[j,2],st[j,3])*cm
            if touch.sum()==0: add.append(('apart',round(a,1),round(L,1)));continue
            ys,xs=np.nonzero(touch);p=np.array([xs.mean(),ys.mean()]);tips=[to.N[u] for u in to.inc if to.inc[u] and to.deg(u)==1];jn=[to.N[u] for u in to.inc if to.inc[u] and to.deg(u)>2]
            dt=min([np.hypot(*(p-t[:2]))-t[2] for t in tips],default=9e9);dj=min([np.hypot(*(p-t[:2]))-t[2] for t in jn],default=9e9);add.append(('tip' if dt*cm<1.5 and dt<=dj else 'joint' if dj*cm<1. else 'edge',round(a,1),round(L,1)))
        T.append((i,r['label'],ko,kn,round((o&n).sum()/o.sum(),4),round((n.sum()-(o&n).sum())/n.sum(),3),add))
    for t in T: print(*t)
    print('kept >=.98:',sum(t[4]>=.98 for t in T),'| tips more/same/fewer',sum(t[3]>t[2] for t in T),sum(t[3]==t[2] for t in T),sum(t[3]<t[2] for t in T))
    import collections;print(collections.Counter(a[0] for t in T for a in t[6]))
