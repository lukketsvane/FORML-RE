"""Hundreds of goats laid on each other, turned one way and brought to one length of back; the mean goat of each place over them"""
from mean import *
import cv2
also_atlas();t=pd.read_pickle('deep/goats/both.pkl');print(t.reg.value_counts().to_dict())
W,H=141,158;fig=page(W,H);ax=canvas(fig);S=31.;PX=30   # mm a back; pixels a mm
cw,ch=70.5,79
for i,r in enumerate(ORDER):
    q=t[t.reg==r];x0=.5+(cw+0)*(i%2);y0=H-ch*(i//2+1)+(0);ox,oy=21.5,25.;A=np.zeros((int(ch*PX),int(cw*PX)),np.float32);n0=0
    for f in q.id:
        if np.abs(np.vstack(inframe(f))-[.5,.3]).max()>1.75: n0+=1;continue
        im=np.zeros(A.shape,np.uint8);P=[np.round(np.c_[(p[:,0]*S+ox)*PX,(ch-(p[:,1]*S+oy))*PX]*16).astype(np.int32) for p in inframe(f)];cv2.fillPoly(im,P,1,shift=4,lineType=cv2.LINE_AA);A+=im
    A/=len(q)-n0;g=1-.86*np.clip(A/.55,0,1)**.62;yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]];e=np.minimum.reduce([xx,yy,A.shape[1]-1-xx,A.shape[0]-1-yy])/(5*PX);g=1-(1-g)*np.clip(e,0,1)
    ax.imshow(g,cmap='gray',vmin=0,vmax=1,extent=(x0,x0+cw,y0,y0+ch),zorder=1,interpolation='antialiased',aspect='auto')
    M=mean(q);T=lambda X:(x0+ox+X[:,0]*S,y0+oy+X[:,1]*S)
    for lw,c,z in [(3.6,'white',4),(1.9,INK,5)]:
        for X in M['l']+[M['h'],M['t'],M['m'],np.array([[0,0],[1.,0]])]: ax.plot(*T(X),color=c,lw=lw,solid_capstyle='round',solid_joinstyle='round',zorder=z)
    ax.text(x0+2,y0+3.2,NAME[r],fontsize=10.5,va='center');ax.text(x0+cw-3,y0+3.2,str(len(q)-n0),fontsize=10.5,va='center',ha='right',style='italic')
    p=lambda X:np.hypot(*np.diff(X,axis=0).T).sum();print(r,M['n4'],n0,'horn',round(p(M['h']),2),'legs',[round(p(x),2) for x in M['l']],'tail',round(p(M['t']),2))
ax.set_xlim(0,W);ax.set_ylim(0,H);fig.savefig('deep/goats/figs/cloud_both.pdf',dpi=600);fig.savefig('deep/goats/figs/cloud_both.png',dpi=150)
