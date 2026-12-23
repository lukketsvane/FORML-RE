"""Four sketches from Quick, Draw!, stroke by stroke, at the strokes that add one limb. Two that repeat, two that do not."""
import sys,pickle;sys.path.insert(0,'work')
import pandas as pd
from draw import *
K=pickle.load(open('work/stroke_pick.pkl','rb'));T=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);H=pd.read_pickle('work/stroke_table.pkl');keys=[k for k in H.index if k in K]
if len(sys.argv)>1 and sys.argv[1]=='list': print(H.loc[keys].assign(i=range(len(keys)))[['i','word','k','known','b','share']].to_string());sys.exit()
P=[int(a) for a in sys.argv[1:]] or [0,2,25,30];N=6;W,RH=141,21;Ht=RH*len(P)+5;fig=page(W,Ht);ax=canvas(fig)
for r,i in enumerate(P):
    w,d=K[keys[i]];J=sorted(T[T.key==keys[i]].j)[-N:];X=np.vstack([np.c_[q[0],q[1]] for q in d[:J[-1]]]).astype(float);lo,h=X.min(0),X.max(0);c=(lo+h)/2;z=min(20.5/(h-lo)[0],16/(h-lo)[1]);y=Ht-RH*(r+.5)-(2.2 if r<2 else 5);cw=W/N
    for n,j in enumerate(J):
        x=(n+.5+(N-len(J)))*cw
        for t,q in enumerate(d[:j]): p=(np.c_[q[0],q[1]]-c)*[z,-z]+[x,y];ax.plot(p[:,0],p[:,1],color=INK if t==j-1 else '#a6a6a6',lw=3.1 if t==j-1 else 1.7,solid_capstyle='round',solid_joinstyle='round',zorder=3 if t==j-1 else 2)
    print(i,w,len(J))
fig.savefig('work/figs/hand2.pdf');fig.savefig('work/figs/hand2.png',dpi=130)
