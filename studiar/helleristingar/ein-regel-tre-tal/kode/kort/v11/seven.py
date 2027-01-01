"""One runner, seven places. The runner of the Brandberg without the sixth limb, and the same limb set on each of the seven stretches in turn: six times a row (grey), once three pairs (black)."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from fig_runner import *
from form import canon
A7=sorted(S,key=lambda p:(-mid(p)[1]))                                    # the seven stretches, from the top, numbered as on the big page
Y,X=np.mgrid[0:N,0:N];cut=((full>0)&(less==0)).astype(np.uint8);_,l,st,_=cv2.connectedComponentsWithStats(cut);cut=(l==st[1:,4].argmax()+1).astype(np.uint8)
DT=cv2.distanceTransform(less,cv2.DIST_L2,5)/s                            # half breadth of what is left, in shares of the figure
c0=max(cv2.findContours(cut,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float);lp=np.c_[(c0[:,0]-pad)/s-.5,.5-(c0[:,1]-pad)/s]
g=goner;run=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))];rb0=rb;foot=np.array([np.interp(rb0,run,g[:,0]),np.interp(rb0,run,g[:,1])]);ax0=(g[-1]-foot);L0=np.hypot(*ax0);ax0=ax0/L0
rot=lambda a,b:np.array([[a@b,-(a[0]*b[1]-a[1]*b[0])],[a[0]*b[1]-a[1]*b[0],a@b]])    # turns a into b
val=lambda p:DT[int(np.clip(round((.5-p[1])*s+pad),0,N-1)),int(np.clip(round((p[0]+.5)*s+pad),0,N-1))]
def place(j,f,side,tilt,grow=1.):
    p=A7[j];c=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];q=mid(p,f);a,b=mid(p,max(0,f-.06)),mid(p,min(1,f+.06));t=(b-a)/np.hypot(*(b-a));n=np.array([-t[1],t[0]])*side;ca,sa=np.cos(tilt),np.sin(tilt);d=np.array([ca*n[0]-sa*n[1],sa*n[0]+ca*n[1]])
    z=0.
    while val(q+d*z)>.004 and z<.3: z+=.002                                 # out to the skin
    fo=q+d*(z-.012);R=rot(ax0,d);T=lambda P:(P-foot)@R.T*grow+fo;return T(lp),np.vstack([q[None],T(np.vstack([foot[None],g[run>rb0]]))]),z
def make(j,f,side,tilt,grow=1.):
    P,line,z=place(j,f,side,tilt,grow);m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[np.round(px(P)*16).astype(np.int32)],1,shift=4);w=max(3,int(.028*s*grow));cv2.line(m,tuple(int(v) for v in px(line[0][None])[0]),tuple(int(v) for v in px(line[1][None])[0]),1,w)
    u=smooth(((less>0)|(m>0)).astype(np.uint8),9);_,l,st,_=cv2.connectedComponentsWithStats(u);u=(l==st[1:,4].argmax()+1).astype(np.uint8);return u,line
if __name__=='__main__':
    for n,p in enumerate(A7): print(n+1,'limb' if tip(p) else 'body','mid',mid(p).round(2),'length',round(float(length(p)),2))
    print('limb length',round(float(L0),3),'root radius',round(float(rb0),3))
