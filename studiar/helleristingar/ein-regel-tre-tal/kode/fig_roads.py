"""Five roads to one count, each shown on its way to a figure with eight limbs, with the shares it gives of the four forms. Black, what is new; grey, what was there or what is lost."""
import sys,pickle;sys.path.insert(0,'work')
import cv2
from throw import *
from draw import *
from base import forms,LAW
from others import blobs
from alpha import grow as shares
from skel2 import Tree,body
from final import TAU,S as SZ
F8=forms(8,True);OLD='#a3a3a3'
def put(ax,C,B,x,y,s,frame,sd,color=INK,z=3,N=500):
    """some curves in the rough hand, in the frame that the whole row shares"""
    if not C: return
    P=trace([(0,0,c) for c in C],B,np.random.default_rng(seed('road',sd)),N=N,rough=1.15,frame=frame)[0];ax.add_patch(PathPatch(path([p*s+[x,y] for p in P]),facecolor=color,edgecolor='none',zorder=z))
def coin(seed,ends=7):
    """a line from the foot that ends or forks at the toss of a coin; frames by generation"""
    for t in range(4000):
        r=np.random.default_rng([seed,t]);T={0:None};D={0:0};ch={};st=[0];n=1
        while st and n<40:
            u=st.pop(0)
            if r.random()<.5:
                ch[u]=[n,n+1]
                for v in ch[u]: T[v]=u;D[v]=D[u]+1;st.append(v)
                n+=2
        L=[u for u in T if u not in ch]
        if not st and len(L)==ends and max(D.values())==4: break
    order=[]
    def go(u):
        if u in ch: go(ch[u][0]);go(ch[u][1])
        else: order.append(u)
    go(0);X={u:i for i,u in enumerate(order)}
    def px(u):
        if u not in X: X[u]=np.mean([px(v) for v in ch[u]])
        return X[u]
    px(0);P={u:np.array([X[u]*.95,(D[u]+1)*1.25]) for u in T};A={'r':[0],0:['r']}
    for u,c in ch.items():
        for v in c: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    N={u:i for i,u in enumerate(A)};return T,D,P,ch,canon({N[u]:[N[v] for v in w] for u,w in A.items()})
if __name__=='__main__':
    W_,H=141,148;fig=page(W_,H);ax=canvas(fig);cw=17.2;s=15.6;X=[8+i*cw for i in range(5)];CX=[96.6+j*12.8 for j in range(4)];rh=23.4;y0=H-30.2
    for j,f in enumerate(F8): icon(ax,f,CX[j],H-6.5,10.4,1.3,color=INK if j else '#8f8f8f')
    T=['A limb at a time, on any stretch','A line that ends or forks at the toss of a coin','A bigger figure of the count that loses limbs by lot','Copies of copies: one limb lost, one gained','Blots cut out of noise']
    law8=100*LAW[8];Q=[x for x in pickle.load(open('work/moreblobs.pkl','rb')) if x[0]==8];sh=[law8]*4+[np.array([100*np.mean([x[1]==f for x in Q]) for f in F8])]
    ax.text(0,H-16.2,'The count',fontsize=9.8,weight='semibold',va='center');[ax.text(CX[j],H-16.2,f'{law8[j]:.1f}',fontsize=9.8,ha='center',va='center',weight='semibold') for j in range(4)];ax.plot([0,W_],[H-19.4]*2,color=INK,lw=.5)
    for r in range(5):
        y=y0-r*rh-5;ax.text(0,y+s/2+2.4,T[r]+('' if r<4 else f', {len(Q)} found'),fontsize=9.6,va='center')
        for j in range(4): ax.text(CX[j],y,f'{sh[r][j]:.1f}' if r<4 else f'{sh[r][j]:.0f}',fontsize=9.8,ha='center',va='center')
        if r==0:
            G=throw(8,12,B=.055,keep=True);f=G[-1].box()
            for i,g in enumerate(G[2:]): g.show(ax,X[i],y,s,i,frame=f,color=OLD,new=g.last,only=INK,edge=0,rough=1.15,N=500)
        if r==1:
            T_,D_,P,ch,_=coin(5);R=[np.array([P[0][0],0.]) if T_[u] is None else P[T_[u]] for u in T_];b=np.vstack(list(P.values())+[R[0]]);f=((b.min(0)+b.max(0))/2*[1,-1],np.ptp(b,0).max()*1.08);w=f[1]*.055
            for i in range(5):
                for new in (0,1): put(ax,[np.linspace(a,P[u],12)*[1,-1] for a,u in zip(R,T_) if (D_[u]==i if new else D_[u]<i)],w,X[i],y,s,f,(r,i,new),INK if new else OLD,3+new)
        if r==2:
            q=np.random.default_rng(5);g=throw(12,33,B=.05);f=g.box()
            for i in range(5):
                h=g.copy();t=h.T[int(q.integers(len(h.T)))];C=h.lose(t) if i<4 else None;h.show(ax,X[i],y,s,i,frame=f,rough=1.15,N=500)
                if C is not None: put(ax,[C[int(len(C)*.1):]],g.B,X[i],y,s,f,(r,i),'#b9b9b9',2)
                g=h
        if r==3:
            q=np.random.default_rng(3);g=throw(8,21,B=.055);f=(g.box()[0],g.box()[1]*1.12);new=None
            for i in range(5):
                while True:
                    h=g.copy();t=h.T[int(q.integers(8))]
                    if t==new: continue
                    C=h.lose(t);n=h.copy()
                    if n.any(L=(.2,.36)) and abs(np.vstack([e[0] for e in n.E])-f[0]).max()<f[1]*.5: break
                (h if i<4 else g).show(ax,X[i],y,s,i,frame=f,color='#5c5c5c' if new is None else '#5c5c5c',new=new,only=INK,edge=0,rough=1.15,N=500)
                if i<4: put(ax,[C[int(len(C)*.1):]],g.B,X[i],y,s,f,(r,i),'#c2c2c2',2)
                g=n;new=n.last
        if r==4:
            n=0;sd=1003
            while n<5:
                for b in blobs(sd,.45,12):
                    fr,m,share,*_=body(b,2);t=Tree(fr);t.prune(TAU*SZ,1.);ks=[u for u in t.inc if t.inc[u]]
                    if share<.95 or sum(t.deg(u)==1 for u in ks)!=8 or n>=5: continue
                    im=np.pad(b,12).astype(np.uint8);c=max(cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0].astype(float);lo,hi=c.min(0),c.max(0);f=((lo+hi)/2,(hi-lo).max()*1.02);from matplotlib.patches import Polygon;ax.add_patch(Polygon((c-f[0])/f[1]*[s,-s]+[X[n],y],facecolor='#c9c9c9',edgecolor='none',zorder=2));put(ax,[np.asarray(p,float)[:,:2] for _,_,_,p in t.E.values()],f[1]*.034,X[n],y,s,f,(r,n),INK,4);n+=1
                sd+=1
    y=y0-5*rh+4.9;ax.plot([0,W_],[y+5]*2,color=INK,lw=.5);e=100*shares(1e-9,12)[8]
    for t,v in (('Not the count: only limbs fork',[f'{x:.1f}' for x in e]),('Not the count: every limb beside the last one',['100','0','0','0'])):
        ax.text(0,y+1.2,t,fontsize=9.6,va='center');[ax.text(CX[j],y+1.2,v[j],fontsize=9.8,ha='center',va='center') for j in range(4)];y-=5.2
    fig.savefig('work/figs/roads.pdf');fig.savefig('work/figs/roads.png',dpi=150)
