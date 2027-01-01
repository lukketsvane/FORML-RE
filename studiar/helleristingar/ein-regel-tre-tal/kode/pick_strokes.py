"""Sketches in which many strokes in a row each add exactly one limb."""
import sys,json,pickle;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from draw import *;from others import sketches
A=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];g=A.groupby('key').agg(word=('word','first'),n=('j','size'),k=('k','max'),known=('known','sum'),b=('b','sum'),j0=('j','min'),j1=('j','max'),strokes=('n','first'));g=g[(g.known>=4)&(g.j1-g.j0+1==g.n)];print(len(g));g['share']=g.b/g.known
hi=g.sort_values(['n','share'],ascending=[False,False]);hi=pd.concat([hi[hi.share>=.8].head(32),hi[hi.share<=.35].head(40)]);K={k:None for k in hi.index}
for a in ((60,0),(60,60)):
    for w,d,q in sketches(*a):
        if q in K: K[q]=(w,d)
pickle.dump({k:v for k,v in K.items() if v},open('work/stroke_pick.pkl','wb'));hi.to_pickle('work/stroke_table.pkl')
n=12;s=14;I=[k for k in hi.index if K[k]];fig=page(n*(s+2),(len(I)//n+1)*(s+5));ax=canvas(fig)
for i,k in enumerate(I):
    w,d=K[k];X=np.vstack([np.c_[q[0],q[1]] for q in d]);lo,h=X.min(0),X.max(0);c=(lo+h)/2;z=s/(h-lo).max();x=(i%n+.5)*(s+2);y=((len(I)//n)-i//n+.5)*(s+5)-1
    for t,q in enumerate(d): P=(np.c_[q[0],q[1]]-c)*[z,-z]+[x,y];ax.plot(P[:,0],P[:,1],color=INK,lw=1,solid_capstyle='round');ax.text(*P[-1],str(t+1),fontsize=3.6,color='#c00000')
    r=hi.loc[k];ax.text(x-s/2,y+s/2+.6,f'{i} {w} k{r.k} {r.n}st b{r.b}/{r.known}',fontsize=4.2)
fig.savefig('work/stroke_pick.png',dpi=170)
