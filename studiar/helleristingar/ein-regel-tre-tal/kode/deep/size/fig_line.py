"""Eight large figures, the same with the line of a small one from their rock, and that small one, all drawn to one length."""
import sys;sys.path.insert(0,'deep/size')
from thickdraw import *
import eye
also_atlas();A=pd.read_parquet('deep/size/match_far1.parquet');A=A[~A.s.isin(AVOID)&~A.l.isin(AVOID)].reset_index(drop=True)
I=[250,713,231,629,57,308,82,561];W,H=141,178;fig=page(W,H);ax=canvas(fig);S=27.;XS=(24,71,118)
def box(P): X=np.vstack(P);return X.min(0),X.max(0)
rows=[]
for i in I:
    x=A.loc[i];q=[outline(x.l),broad(x.l,x.r/496),outline(x.s)];s=[min(30/np.ptp(np.vstack(p),0)[0],19.5/np.ptp(np.vstack(p),0)[1]) for p in q];m=min(s);rows.append((x,q,[S if False else m]*3))
h=[max(np.ptp(np.vstack(p),0)[1]*s for p,s in zip(q,S3)) for _,q,S3 in rows];top=H-9;gap=(top-sum(h))/(len(I));y=top-.2*gap
for (x,q,S3),hh in zip(rows,h):
    y-=hh+(gap if x.name!=I[0] else .3*gap)
    for j,(p,s) in enumerate(zip(q,S3)):
        lo,hi=box(p);X=XS[j];c=np.array([X-(lo+hi)[0]/2*s,y-lo[1]*s])
        if j==1: put(ax,p,*c,s)
        else: soft(ax,(x.l,None,x.s)[j],*c,s)
        ax.text(X+22,y+.2,str([x.kl,x.kl1,x.ks][j]),fontsize=9.5,ha='right',va='bottom',style='italic')
for X,t in zip(XS,('large','large, with the small one’s line','small, enlarged')): ax.text(X,H-1,t,fontsize=9.5,ha='center',va='top')
fig.savefig('deep/size/figs/line.pdf');fig.savefig('deep/size/figs/line.png',dpi=150);print(gap,[(r[0].kind,round(r[0].R,1),r[0].rock) for r in rows])
