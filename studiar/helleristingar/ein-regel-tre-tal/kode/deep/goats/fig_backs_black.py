"""Goats of four places, all with one length of back, the legs in black. Chosen by eye from sheets drawn evenly over the length of the horn."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/goats')
from legs_black import *
ID=dict(Altai='kyzyl85-p133-18 kyzyl85-p146-41 kyzyl85-p135-41 kyzyl85-p053-01 kyzyl85-p090-54 kyzyl85-p060-41 kyzyl85-p081-31',Indus='manp3-t051-06 manp11-t010-05 manp3-t054-06 manp7-t015-11 manp11-t031-17 manp3-t057-04 manp7-t014-06',Geghama='geghama-martirosyan1981-w6-p221-05 geghama-martirosyan1981-w6-p182-13 geghama-martirosyan1981-w6-p187-05 geghama-martirosyan1981-w6-p180-13 geghama-martirosyan1981-w6-p186-06 geghama-martirosyan1981-w6-p171-21 eurasia-geghama71-p135-01',Syunik='syunik70-p299-21 syunik70-p252-08 syunik70-p267-08 syunik70-p259-10 syunik70-p102-03 syunik70-p265-17 syunik70-p181-26')
A=list(pd.read_pickle('deep/goats/both.pkl').id);f_=lambda n:next(i for i in A if i.endswith(n[-14:]))
SNOUT=f_('geghama-martirosyan1981-w6-p171-21')                                    # its snout was read as a fourth leg
def area(p): x,y=np.asarray(p).T;return abs(.5*(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1))))
def goat(ax,f,x,y,S,light):
    P=inframe(f);c,w=norm(P);F=Fig(raster([np.asarray(p,float)*[1,-1] for p in P],900));Y,leg,*_=frame(L[f]);I=[F.edge((Y[j][-1]-c)/w) for j in leg if f!=SNOUT or Y[j][-1][0]<1];R=F.region;F.region=lambda I:[p for p in R(I) if area(p)>.001];F.draw(ax,x+c[0]*S,y+c[1]*S,w*S,I,own=[(p-c)/w for p in P],light=light)
W,H=141,136;fig=page(W,H);ax=canvas(fig);S=11.6;y=H
for r,h in zip(ORDER,[29,37,35,35]):
    y-=h;g=y+8.5;ax.text(0,y+h-4.6,NAME[r],fontsize=10.5,va='center');ax.plot([0,W],[g,g],color=MID,lw=.35,zorder=1);ax.plot([0,W],[g-S/3,g-S/3],color=MID,lw=.35,zorder=1)
    F=[f_(n) for n in ID[r].split()];Q=[[p*S for p in inframe(f)] for f in F];lo=[np.vstack(P)[:,0].min() for P in Q];hi=[np.vstack(P)[:,0].max() for P in Q];gap=(W-1-sum(hi)+sum(lo))/6;x=.5
    for i,f in enumerate(F): goat(ax,f,x-lo[i],g,S,light='#b4b4b4');x+=hi[i]-lo[i]+gap
ax.set_xlim(0,W);ax.set_ylim(0,H);fig.savefig('deep/goats/figs/backs_black.pdf');fig.savefig('deep/goats/figs/backs_black.png',dpi=170)
