"""123 figures with eight limbs thrown by the rule, beside the 123 clear painted figures with eight limbs. Four heaps, one for each form."""
import sys;sys.path.insert(0,'work')
from throw import *
from draw import *
from base import pd,usable,forms,LAW
from fig_people import tiny
D=pd.read_parquet('work/D.parquet');q=D[usable(D)&~D.dup&(D.technique=='painting')&(D.k_t33==8)&(D['c1.0']==D.cub_t33)];F=sorted(forms(8,True),key=lambda c:-LAW[8][forms(8,True).index(c)])
G=[throw(8,1000+i,B=.05) for i in range(len(q))];assert all(G);T=[code(g) for g in G]                       # the first 123 throws, whatever they gave
W,CW,RH,CX=141,7.45,7.55,70.5;PER=8;H=166;fig=page(W,H);ax=canvas(fig);y=H-6.6
ax.text(CX-10.5,H-1,'thrown',fontsize=9.6,ha='right',va='top',style='italic');ax.text(CX+10.5,H-1,'painted',fontsize=9.6,ha='left',va='top',style='italic')
for f in F:
    A=[g for g,t in zip(G,T) if t==f];B=list(q[q.cub_t33==f].sample(frac=1,random_state=3).id);col='#8f8f8f' if f==F[0] else INK;n=max(len(A),len(B));rows=-(-n//PER);icon(ax,f,CX,y-6.4,10.5,1.2,color=col)
    for x,m,h in ((CX-4.4,len(A),'center'),(CX+4.4,len(B),'center')): ax.text(x,y-14.6,str(m),fontsize=9.6,ha=h,va='center')
    for i,g in enumerate(A): g.show(ax,CX-10.5-CW*(i%PER+.5),y-RH*(i//PER+.5),6.9,i,color=col,N=300,rough=1.2,thick=1.05)
    for i,d in enumerate(B): tiny(ax,d,CX+10.5+CW*(i%PER+.5),y-RH*(i//PER+.5),6.9,6.9,col)
    y-=max(rows*RH,17.5)+3.2
print('thrown',[T.count(f) for f in F],'painted',[int((q.cub_t33==f).sum()) for f in F],'the count',[round(123*LAW[8][forms(8,True).index(f)],1) for f in F],'left at the foot',round(y,1));fig.savefig('work/figs/heaps.pdf');fig.savefig('work/figs/heaps.png',dpi=150)
