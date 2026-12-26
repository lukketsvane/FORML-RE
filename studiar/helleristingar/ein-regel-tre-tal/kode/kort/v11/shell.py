"""The shell of forms. A chamber for every form with four to twelve limbs, growing outwards limb by limb (a thick wall where a limb is added), within a number of limbs from the commonest by the count to the rarest. White: a clear figure; grey: a figure with a joint in doubt. The mouth is for the rarest form, the only one no figure has.
python v11/shell.py"""
import sys,os;sys.path[:0]=['v11/free','work']
from lib import *;import cut
W,H=141,178;L=[(k,j) for k in range(4,13) for j in sorted(range(len(CODE[k])),key=lambda j:(-round(float(LAW[k][j]),9),PAIR[k][j]!=2,j))];n=len(L);assert n==82 and L[-1]==(12,36) and set(L)-set(SHOW)=={(12,36)}
D=table()
for (k,j),i in SHOW.items(): assert int(D.k_t33[i])==k and D.cub_t33[i]==CODE[k][j]
W_=1.42;R=82.2;dth=2*(W_-1)/(W_+1);END=np.pi/2;top=(H-R*(1+W_**-.5))/2-1.5;O=np.array([1.+R*W_**-.25,H-top-R]);bow=-.24      # W_: how much wider the shell is after one turn
fig=page(W,H);ax=canvas(fig)
rad=lambda t:R*W_**(t/(2*np.pi))
def pt(t,f): r=rad(t)*(1/W_+(1-1/W_)*f);a=END-t;return O+np.array([r*np.cos(a),r*np.sin(a)])
curve=lambda t0,t1,f,m=1500: np.array([pt(t,f) for t in np.linspace(t0,t1,m)])
septum=lambda t: np.array([pt(t+bow*dth*4*f*(1-f),f) for f in np.linspace(0,1,48)])
def room(X,t0):
    """the least way, in mm, from the points to the walls of the chamber whose middle is t0; below 0 is outside"""
    d=X-O;r=np.hypot(*d.T);t=END-np.arctan2(d[:,1],d[:,0]);t+=2*np.pi*np.round((t0-t)/(2*np.pi));q=rad(t);f=(r/q-1/W_)/(1-1/W_);h=q*(1-1/W_);b=bow*dth*4*f*(1-f)
    return min((f*h).min(),((1-f)*h).min(),((t-(t0-dth/2+b))*r).min(),((t0+dth/2+b-t)*r).min())
def fit(P,t0,mar,cap):
    """largest scale and best place for a figure in its chamber"""
    X=np.vstack([p[::max(1,len(p)//150)] for p in P]);s=rad(t0)*(1-1/W_)
    def big(c):
        if room(X*cap+c,t0)>=mar: return cap
        a,b=0.,cap
        for _ in range(16):
            z=(a+b)/2
            if room(X*z+c,t0)>=mar: a=z
            else: b=z
        return a
    best=(0,None)
    for df,du in ((.5,0),(.42,-.16),(.42,.16),(.58,-.16),(.58,.16)):
        c=pt(t0+(bow*.67+du)*dth,df);z=big(c);st=s*.12
        while st>s*.004:
            m=max((big(c+st*np.array([np.cos(u),np.sin(u)])),u) for u in np.linspace(0,2*np.pi,9)[:-1])
            if m[0]>z+1e-4: z=m[0];c=c+st*np.array([np.cos(m[1]),np.sin(m[1])])
            else: st/=2
        if z>best[0]+1e-3: best=(z,c)
    z,c,mid=best[0]*.92,best[1],pt(t0+bow*dth*.67,.5);st=s*.2;d=lambda p:np.hypot(*(p-mid))      # a little smaller, and then as near the middle of the chamber as the walls allow
    while st>s*.004:
        q=[p for p in (c+st*np.array([np.cos(u),np.sin(u)]) for u in np.linspace(0,2*np.pi,17)[:-1]) if room(X*z+p,t0)>=mar*1.25];p=min(q,key=d) if q else c
        if d(p)<d(c)-1e-4: c=p
        else: st/=2
    return c,z
back=-n*dth-18*np.pi
ax.add_patch(plt.Polygon(np.vstack([curve(back,-dth,1,4000),septum(-dth)[::-1],curve(-dth,back,0,4000)]),closed=True,facecolor=INK,edgecolor='none',zorder=1));ax.add_patch(plt.Circle(O,rad(-n*dth-np.pi)*.8,color=INK,zorder=1))
ax.plot(*curve(-n*dth-5.2*np.pi,-dth,0,6000).T,color='white',lw=.8,zorder=2);ax.plot(*curve(-dth*1.05-2*np.pi,.8*dth,1,900).T,color=INK,lw=1.1,zorder=3,solid_capstyle='round')
kk=4
for m,(k,j) in enumerate(L[:-1]):
    t=-(n-m-.5)*dth;s=rad(t)*(1-1/W_)
    if m: ax.plot(*septum(t-dth/2).T,color='white',lw=(.6+3.4*rad(t)/R) if k!=kk else .2+.35*rad(t)/R,zorder=2,solid_capstyle='butt')
    kk=k;i=SHOW[k,j];P=body(i);c0,w=frame(P);P=[p-c0 for p in P];c,z=fit(P,t,.045*s+.1,.95*s/np.sqrt(max(w[0]*w[1],.42)));ax.add_patch(PathPatch(compound([p*z+c for p in P]),facecolor='white' if clear(i) else '#a0a0a0',edgecolor='none',zorder=3))
# the mouth is empty
c=pt(-.5*dth,.5);ax.text(c[0]+6.,c[1]+.4,'not found yet',fontsize=12,style='italic',ha='center',va='center')
for e in ('png','pdf'): fig.savefig(f'v11/figs/shell.{e}',dpi=200)
print('chambers',n,'a turn',round(2*np.pi/dth,1),'smallest and largest chamber, mm',round(rad(-n*dth)*(1-1/W_),1),round(R*(1-1/W_),1),'white',sum(clear(i) for i in SHOW.values()),'pdf',os.path.getsize('v11/figs/shell.pdf')//1000,'kB')
