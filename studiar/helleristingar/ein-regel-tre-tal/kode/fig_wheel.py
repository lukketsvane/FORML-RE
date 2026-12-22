"""The space of figures. Every form with four to twelve limbs, each as one figure from the rocks; rings are numbers of limbs. Each form hangs from the form it most often grows out of."""
import sys,json;sys.path.insert(0,'work')
from base import *;from draw import *;from alpha import step
CL=json.load(open('work/clear_fix2.json'));PL=json.load(open('work/plate_pick.json'))
RAD={4:0.,5:11.,6:20.5,7:29.4,8:38.4,9:47.4,10:56.4,11:65.4,12:75.};S={4:9.6,5:9.6,6:9.4,7:9.2,8:9.2,9:9.,10:8.8,11:8.8,12:9.4}
def tree():
    """the likeliest parent of every form, and how likely it is as a parent"""
    U={};Q={}
    for k in range(4,12):
        I,L=step(k);T=(I+L)/(2*k-3);F=law(k,cubic=True)[:,None]*T
        for j in range(F.shape[1]): U[(k+1,j)]=(k,int(F[:,j].argmax()));Q[(k+1,j)]=float(F[:,j].max()/F[:,j].sum())
    return U,Q
def layout():
    U,Q=tree();C={}
    for c,p in U.items(): C.setdefault(p,[]).append(c)
    ax_=lambda n:feats(n[0],True)[n[1]]
    def size(n): return max(1,sum(size(c) for c in C.get(n,[])))
    order={k:[] for k in range(4,13)}
    def go(n):
        order[n[0]].append(n);ch=sorted(C.get(n,[]),key=lambda c:(-law(c[0],cubic=True)[c[1]]))
        # the main line in the middle, the rest on either side of it
        l=ch[1::2][::-1]+ch[:1]+ch[2::2]
        for c in l: go(c)
    go((4,0));A={};N=len(order[12])
    for i,n in enumerate(order[12]): A[n]=2*np.pi*i/N
    # inner rings: at the mean of their children, childless ones between their neighbours, never closer than their size
    for k in range(11,3,-1):
        o=order[k];t=[np.angle(np.mean([np.exp(1j*A[c]) for c in C[n]]))%(2*np.pi) if n in C else np.nan for n in o];t=np.array(t,float)
        # unwrap in order
        last=None
        for i in range(len(t)):
            if np.isnan(t[i]): continue
            while last is not None and t[i]<last-1e-6: t[i]+=2*np.pi
            last=t[i]
        if np.isnan(t).any():
            ix=np.arange(len(t));g=~np.isnan(t);x=np.r_[ix[g][-1]-len(t),ix[g],ix[g][0]+len(t)];y=np.r_[t[g][-1]-2*np.pi,t[g],t[g][0]+2*np.pi];t=np.interp(ix,x,y)
        gap=S[k]*1.28/max(RAD[k],1)
        for _ in range(400):
            for i in range(len(t)):
                j=(i+1)%len(t);d=t[j]-t[i]+(2*np.pi if j<=i else 0)
                if len(t)>1 and d<gap: m=(gap-d)/2;t[i]-=m;t[j]+=m
        for n,a in zip(o,t): A[n]=a
    return A,U,C,Q
if __name__=='__main__':
    from matplotlib.patches import Circle
    A,U,C,Q=layout();one={k:int(np.argmax(law(k,cubic=True)==0)) for k in ()};D=pd.read_parquet('work/D.parquet').set_index('i')
    row12=(12,int([j for j in range(37) if feats(12,True)[j][2]==1][0]));turn=np.pi/2-A[row12];W=H=165;fig=page(W,H);ax=canvas(fig);cx=cy=W/2
    ROW={k:int([j for j in range(len(forms(k,True))) if feats(k,True)[j][2]<=1][0]) for k in range(4,13)}
    for k in range(5,12): A[(k,ROW[k])]=A[row12]
    A[(7,1)]=np.deg2rad(-14)-turn;A[(6,1)]=np.deg2rad(168)-turn
    P={n:np.array([cx+RAD[n[0]]*np.cos(a+turn),cy+RAD[n[0]]*np.sin(a+turn)]) for n,a in A.items()}
    for k in range(5,13): ax.add_patch(Circle((cx,cy),RAD[k],facecolor='none',edgecolor='#ececec',lw=.4,zorder=0))
    for c,p in U.items():
        a,b=P[p],P[c];u=(b-a)/np.hypot(*(b-a));ax.plot([a[0],b[0]],[a[1],b[1]],color='#7a7a7a',lw=.55,zorder=1,solid_capstyle='butt')
    n=0
    for (k,j),p in P.items():
        c=forms(k,True)[j];key=f'{k}.{j}';f=CL.get(key);clear=f is not None;f=f or PL[key];ax.add_patch(Circle(p,S[k]*.545,facecolor='white',edgecolor='none',zorder=2))
        if f is None: ax.add_patch(Circle(p,S[k]*.5,facecolor='white',edgecolor=INK,lw=.7,ls=(0,(2,1.6)),zorder=3));print('empty',key,p.round(1));continue
        r=D.loc[f];assert r.k_t33==k and r.cub_t33==c,(key,f,r.k_t33);assert not clear or r['c1.0']==c,key;figure(ax,r.id,*p,S[k],color=INK if clear else '#9a9a9a');n+=clear
        if '--id' in sys.argv: ax.text(p[0],p[1]-S[k]*.55,f'{key} {f}',fontsize=4.5,color='#c00000',ha='center',zorder=9)
    for k in range(4,13): p=P[(k,ROW[k])];ax.text(p[0]+S[k]*.5+.7,p[1]-S[k]*.42,str(k),fontsize=8.5,ha='left',va='center',zorder=6,bbox=dict(facecolor='white',edgecolor='none',pad=.4))
    fig.savefig('work/figs/wheel.pdf');fig.savefig('work/figs/wheel.png',dpi=170);print('clear',n)
