"""Five roads to one count, each shown on its way to a figure with eight limbs, with the shares it gives of the four eight-limbed forms."""
import sys,pickle;sys.path.insert(0,'work')
import io,contextlib
from fig_grown import Grow,grow as grown
from pick import *;from others import blobs;from alpha import grow as shares
from skel2 import Tree,body
from final import TAU,S as SZ
import cv2;from form import canon
F8=forms(8,True);SEEDS=dict(a=None,b=None,c=None,d=None,e=None)
def fit(C,x,y,s,box=None):
    X=np.vstack(C) if box is None else box;lo,hi=X.min(0),X.max(0);z=s/(hi-lo).max();return lambda P:(P-(lo+hi)/2)*z+[x,y]
def line(ax,P,color=INK,lw=.9,**k): ax.plot(P[:,0],P[:,1],color=color,lw=lw,solid_capstyle='round',solid_joinstyle='round',**k)
def tips(E):
    d={}
    for _,u,v in E: d[u]=d.get(u,0)+1;d[v]=d.get(v,0)+1
    return d
def loose(E):
    d=tips(E);return [j for j,(_,u,v) in enumerate(E) if d[u]==1 or d[v]==1]
def lost(E,j):
    """take one limb away; the joint it stood on closes"""
    E=list(E);C,u,v=E.pop(j);d=tips([(C,u,v)]+E);q=v if d[u]==1 else u;r=[i for i,(_,a,b) in enumerate(E) if q in (a,b)]
    if len(r)==2:
        (A,a,b),(B,c,e)=E[r[0]],E[r[1]];A=A if b==q else A[::-1];a0=a if b==q else b;B=B if c==q else B[::-1];e0=e if c==q else c;E=[x for i,x in enumerate(E) if i not in r]+[(np.vstack([A,B]),a0,e0)]
    return E,C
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
    arg=dict(a.split('=') for a in sys.argv[1:] if '=' in a);W_,H=141,146;fig=page(W_,H);ax=canvas(fig);cw=16.8;s=14.2;X=[7.4+i*cw for i in range(5)];CX=[96.5+j*12.9 for j in range(4)];rh=22.9;y0=H-29.4
    for j,f in enumerate(F8): icon(ax,f,CX[j],H-7,10.5,.8)
    T=['A limb at a time, on any stretch','A line that ends or forks at the toss of a coin','A bigger figure that loses limbs at random','Copies of copies, each one limb out: one lost, one gained','Blots cut out of noise']
    law8=100*LAW[8];B=[x for x in pickle.load(open('work/moreblobs.pkl','rb')) if x[0]==8];sh=[law8]*4+[np.array([100*np.mean([x[1]==f for x in B]) for f in F8])]
    ax.text(0,H-16.4,'The count',fontsize=9.8,weight='semibold',va='center');[ax.text(CX[j],H-16.4,f'{law8[j]:.1f}',fontsize=9.8,ha='center',va='center',weight='semibold') for j in range(4)];ax.plot([0,W_],[H-19.6]*2,color=INK,lw=.5)
    for r in range(5):
        y=y0-r*rh-5;ax.text(0,y+s/2+2.6,T[r]+('' if r<4 else f', {len(B)} found'),fontsize=9.6,va='center')
        for j in range(4): ax.text(CX[j],y,f'{sh[r][j]:.1f}' if r<4 else f'{sh[r][j]:.0f}',fontsize=9.8,ha='center',va='center')
        if r==0:
            g=grown(int(arg.get('a',176)),8,0.);Z=g.hist
            for i,k in enumerate(range(4,9)):
                f=fit(Z,X[i],y,s);[line(ax,f(C),'#a0a0a0' if n<k-2 else INK,.95 if n<k-2 else 1.9) for n,C in enumerate(Z[:k-1])]
        if r==1:
            T_,D_,P,ch,c=coin(int(arg.get('b',5)));box=np.vstack(list(P.values())+[np.array([P[0][0],0.])])
            for i in range(5):
                f=fit(None,X[i],y,s,box)
                for u in T_:
                    if D_[u]>i: continue
                    a=np.array([P[0][0],0.]) if T_[u] is None else P[T_[u]];q=np.array([a,[P[u][0],a[1]+.25],P[u]]) if False else np.array([a,P[u]]);line(ax,f(q),INK if D_[u]==i else '#a0a0a0',1.6 if D_[u]==i else .95)
        if r==2:
            rng=np.random.default_rng(int(arg.get('c',5)));g=grown(int(arg.get('c0',171)),12,0.);E=[(C,u,v) for C,u,v in g.E];box=np.vstack(g.hist)
            for i in range(5):
                f=fit(None,X[i],y,s,box);[line(ax,f(C),INK,.95) for C,_,_ in E]
                if i<4: J=loose(E);j=J[rng.integers(len(J))];f=fit(None,X[i],y,s,box);line(ax,f(E[j][0]),'white',1.6,zorder=3);line(ax,f(E[j][0]),'#b5b5b5',1.9,zorder=4);E,_=lost(E,j)
        if r==3:
            rng=np.random.default_rng(int(arg.get('d',2)));g=grown(int(arg.get('d0',239)),8,0.);new=None
            for i in range(5):
                J=loose(g.E);J=[j for j in J if new is None or g.E[j][2]!=new];jl=J[rng.integers(len(J))];f=fit([C for C,_,_ in g.E],X[i],y,s)
                for j,(C,u,v) in enumerate(g.E): line(ax,f(C),INK if new is not None and v==new else '#b5b5b5' if (j==jl and i<4) else '#5a5a5a',1.9 if new is not None and v==new else 1.9 if (j==jl and i<4) else .95,zorder=4 if v==new else 3)
                if i<4:
                    g.E,_=lost(g.E,jl);g.last=None
                    if not g.add(): print('stuck')
                    new=g.last['t']
        if r==4:
            n=0;sd=int(arg.get('e',1003))
            while n<5 and sd<1400:
                for b in blobs(sd,.45,12):
                    fr,m,share,*_=body(b,2);t=Tree(fr);t.prune(TAU*SZ,1.);ks=[u for u in t.inc if t.inc[u]]
                    if share<.95 or sum(t.deg(u)==1 for u in ks)!=8 or n>=5: continue
                    im=np.pad(b,12).astype(np.uint8);cs,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=cv2.contourArea)[:,0].astype(float);c=np.c_[c[:,0],-c[:,1]];f=fit([c],X[n],y,s);q=f(c);from matplotlib.patches import Polygon;ax.add_patch(Polygon(q,facecolor='#c4c4c4',edgecolor='none',zorder=2));off=np.array(im.shape)[::-1]
                    for u,v,L,p in t.E.values(): p=np.asarray(p,float);line(ax,f(np.c_[p[:,0],-p[:,1]]),INK,.85,zorder=4)
                    n+=1
                sd+=1
    y=y0-5*rh+4.6;ax.plot([0,W_],[y+5]*2,color=INK,lw=.5);e=100*shares(1e-9,12)[8]
    for t,v in (('Not the count: only the ends of the figure fork',[f'{x:.1f}' for x in e]),('Not the count: every limb beside the last one',['100','0','0','0'])):
        ax.text(0,y+1.2,t,fontsize=9.6,va='center');[ax.text(CX[j],y+1.2,v[j],fontsize=9.8,ha='center',va='center') for j in range(4)];y-=5.2
    fig.savefig('work/figs/roads.pdf');fig.savefig('work/figs/roads.png',dpi=150)
