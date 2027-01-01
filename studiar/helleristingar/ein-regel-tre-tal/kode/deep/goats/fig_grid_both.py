"""D'Arcy Thompson's grid: the goat of all four places stands on squares, and the squares are bent until it is the goat of one place"""
from mean import *
from scipy.interpolate import RBFInterpolator as R
t=pd.read_pickle('deep/goats/both.pkl');A={r:ends(t[t.reg==r]) for r in ORDER};base=np.mean([A[r][0] for r in ORDER],0)
W,H=141,134;fig=page(W,H);ax=canvas(fig);S=28.5;cw,ch=70.5,67
for i,r in enumerate(ORDER):
    P,M=A[r];f=R(base,P,kernel='thin_plate_spline',degree=1);x0=cw*(i%2);y0=H-ch*(i//2+1);T=lambda X:(x0+20+X[:,0]*S,y0+25.5+X[:,1]*S);gx=np.arange(-.4,1.41,.1);gy=np.arange(-.5,1.11,.1);u=np.linspace(0,1,80)
    for a in gx: ax.plot(*T(f(np.c_[np.full(80,a),gy[0]+u*(gy[-1]-gy[0])])),color=MID,lw=.45,zorder=1)
    for b in gy: ax.plot(*T(f(np.c_[gx[0]+u*(gx[-1]-gx[0]),np.full(80,b)])),color=INK if abs(b)<1e-9 else MID,lw=.45,zorder=1)
    for lw,c,z in [(4.6,'white',4),(2.6,INK,5)]:
        for X in M['l']+[M['h'],M['t'],M['m'],np.array([[0,0],[1.,0]])]: ax.plot(*T(X),color=c,lw=lw,solid_capstyle='round',solid_joinstyle='round',zorder=z)
    ax.text(x0+cw/2,y0+3.,NAME[r],fontsize=10.5,va='center',ha='center')
    d=P-base;print(r,M['n4'],M['N'],'legs moved',np.hypot(*d[3:5].T).round(2),'horn moved',np.hypot(*d[5:10].T).round(2),'tail, muzzle',np.hypot(*d[10:].T).round(2))
fig.savefig('deep/goats/figs/grid_both.pdf');fig.savefig('deep/goats/figs/grid_both.png',dpi=150)
