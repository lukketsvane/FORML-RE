"""The four forms with eight limbs, in the rough hand. A ring where two branches that are alike could change places."""
import sys;sys.path.insert(0,'work')
from draw import *
import cut
from base import forms
from mirrors import mirrors,ways,dfact,parse
from matplotlib.patches import Circle
F=sorted(forms(8,True),key=lambda c:-ways(c,8));SD=[int(x) for x in sys.argv[1:5]] or [11,12,13,14];W,H,S=141,47,29;fig=page(W,H);ax=canvas(fig)
for i,c in enumerate(F):
    A=parse(c);M,T=mirrors(c);assert not T;x=(i+.5)*W/4;r=np.random.default_rng(SD[i]);q=cut.lay(A,r,spread=1.15,tries=800,w=(.04,.046),bend=.24,shape=1.05);P,f,*_=cut.trace(q[0],q[1],r,rough=1.3);y=H-16.5
    ax.add_patch(PathPatch(cut.path([p*S+[x,y] for p in P]),facecolor=INK if i else '#8f8f8f',edgecolor='none',lw=0));at={}
    for u,v,X in q[0]: at[u],at[v],at[frozenset((u,v))]=X[0],X[-1],X[len(X)//2]
    for m in M: ax.add_patch(Circle(f(np.array([at[frozenset(m) if isinstance(m,tuple) else m]]))[0]*S+[x,y],1.45,facecolor='white',edgecolor=INK,lw=.9,zorder=6))
    ax.text(x,7.6,f'{len(M)} mirrors',ha='center',va='center',fontsize=9.2,style='italic');ax.text(x,2.6,f'{100*ways(c,8)/dfact(8):.1f} of 100',ha='center',va='center',fontsize=9.2)
fig.savefig('work/figs/mirrors.pdf');fig.savefig('work/figs/mirrors.png',dpi=170)
