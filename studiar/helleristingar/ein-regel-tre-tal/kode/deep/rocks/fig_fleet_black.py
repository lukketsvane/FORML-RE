"""Every ship with countable strokes from one rock (Överby), laid level, longest first, all at one scale; the strokes in black."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/rocks')
from edges import *
q=pd.read_parquet('deep/rocks/_g.parquet');W=141;gap,vs,big=1.8,3,139
g=q[(q.draw=='d06605e6')&~q.id.str.endswith('inverted-animal')].sort_values('L',ascending=False);K=[i.split('-')[-1] for i in g.id];X=[level(r) for r in g.itertuples()];c=big/np.vstack(X[0]).max(0)[0]
def go(ax,H):
    y=H-1;S=[np.vstack(x).max(0)*c for x in X];rows=[[]];w=0
    for i,s in enumerate(S):
        if w+s[0]>W-2 and rows[-1]: rows.append([]);w=0
        rows[-1].append(i);w+=s[0]+gap
    for r in rows:
        h=max(S[i][1] for i in r);tot=sum(S[i][0] for i in r);x=1;gp=min(11,(W-2-tot)/max(1,len(r)-1))
        for i in r:
            if ax is not None: put(ax,X[i],x,y-h,c,'#b4b4b4');put(ax,ink(K[i],X[i]),x,y-h,c,INK)
            x+=S[i][0]+gp
        y-=h+vs
    return y+vs-1
H=-go(None,0)+.5;f=page(W,H);ax=canvas(f);go(ax,H);f.savefig('deep/rocks/figs/fleet_black.pdf');f.savefig('deep/rocks/figs/fleet_black.png',dpi=170);print('%.0f x %.1f mm'%(W,H),'one step at this scale: %.1f mm'%(65*c))
