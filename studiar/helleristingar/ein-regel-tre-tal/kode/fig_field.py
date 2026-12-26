"""A card for the field: thirty figures with six to ten limbs, how many rows the count expects, how many there are, and what the difference says. usage: fig_field.py [seed of the row] [seed of the other]"""
import sys;sys.path.insert(0,'work')
from openw import *
from draw import *
import cut as CUT
from fig_globe import beast
from matplotlib.patches import Rectangle
E,M,C,S,Z=sets();c=E.mclass;ID=pd.read_parquet('work/D.parquet').set_index('i').id;W,H=141,184;fig=page(W,H);ax=canvas(fig)
ax.plot([.4,W-.4,W-.4,.4,.4],[.4,.4,H-.4,H-.4,.4],color=INK,lw=.7)
ROW={k:next(f for f,p in zip(CODE[k],PAIR[k]) if p==2) for k in range(6,11)};PR={k:next(l for l,p in zip(LAW[k],PAIR[k]) if p==2) for k in range(6,11)};print({k:round(10*p,1) for k,p in PR.items()})
row,other=ROW[8],[f for f,p in zip(CODE[8],PAIR[8]) if p==3][0];kw=dict(spread=1.15,w=(.05,.06),bend=.35,rough=1.35)
CUT.cut(ax,row,36,161,36,s=int(sys.argv[1]) if len(sys.argv)>1 else 3,color='#9c9c9c',**kw);CUT.cut(ax,other,105,161,36,s=int(sys.argv[2]) if len(sys.argv)>2 else 3,**kw)
ax.text(36,138.5,'a row',fontsize=13,ha='center',style='italic');ax.text(105,138.5,'not a row',fontsize=13,ha='center',style='italic')
T=[('1','Find thirty figures of one kind, on one coast or in one book, with six to ten\nlimbs each. Whatever sticks out by more than its own breadth is a limb. So is\na head, if it is long enough.'),('2','Pass over those where more than three lines meet in one point, or nearly do.'),
('3','Give each figure its points: nine for six limbs, seven for seven, five for eight,\nthree for nine and two for ten. Add them up and divide by ten. That is how many\nrows the count expects.'),('4','Run a finger down the middle of each. If all the limbs sit along that one line,\nthe figure is a row. Count the rows.'),('5','Find below how many more or fewer you have than the count. In the grey, luck\nis enough. Outside it, something steered.')]
y=132.
for n,s in T: ax.text(5,y,n,fontsize=11,weight='semibold',va='top');ax.text(10.5,y,s,fontsize=10.2,va='top',linespacing=1.2);y-=4.62*(1+s.count('\n'))+1.9
print('text ends at',round(y,1))
K=[('Real\nmammals',M[M.set.str.contains('mammal')],'9c6b6dd4'),('People',E[c=='anthropomorph'],135),('The count',None,None),('Painted\nfigures',E[E.technique=='painting'],74449),('Other\nfour-legged',E[c=='quadruped_other'],1946),('Goats',E[c=='caprid'],90693),('Ships',E[c=='bronze_age_ship'],4830)]
x0,x1,top,lo,hi=9,132,17,-12,12;X=lambda v:x0+(x1-x0)*(v-lo)/(hi-lo);cy=53
q=E[E.k_t33.between(6,10)&(E['c1.0']==E.cub_t33)];b=1.96*np.sqrt(30*np.mean([PR[k]*(1-PR[k]) for k in q.k_t33]));print('luck +-',round(b,2))
ax.add_patch(Rectangle((X(-b),top-1.5),X(b)-X(-b),3,facecolor='#d9d9d9',edgecolor='none',zorder=1));ax.plot([x0,x1],[top,top],color=INK,lw=.8,zorder=3)
for v in range(lo,hi+1): ax.plot([X(v)]*2,[top-(1.5 if v%4 else 2.6),top],color=INK,lw=.6,zorder=3)
for v in range(lo,hi+1,4): ax.text(X(v),top-3.4,f'+{v}' if v>0 else f'−{-v}' if v else '0',fontsize=10,ha='center',va='top')
for j,(n,q,i) in enumerate(K):
    x=11.5+19.67*j;s=14;z=q is None
    if z: v=0;CUT.cut(ax,other,x,cy,s,s=5,**kw)
    else:
        q=q[q.k_t33.between(6,10)&(q['c1.0']==q.cub_t33)];v=30*np.mean([(f==ROW[k])-PR[k] for f,k in zip(q.cub_t33,q.k_t33)])
        if isinstance(i,str): beast(ax,next(k for k in q.key if k.startswith(i)),x,cy,s,INK)
        else: figure(ax,ID[i],x,cy,s)
    ax.text(x,cy-9.3,n,fontsize=9.6,ha='center',va='top',linespacing=1.05,weight='semibold' if z else 'normal');ax.plot([x,X(v)],[cy-18.6,top+2.2],color=INK if z else '#a8a8a8',lw=1.2 if z else .6,zorder=2);ax.plot(X(v),top,'o',ms=5 if z else 4,color=INK,mec='white',mew=.6,zorder=5);print(n.replace('\n',' '),round(v,1),'' if z else len(q))
ax.text(W/2,5.2,'rows more or fewer than the count expects, in thirty figures',fontsize=9.6,ha='center',va='center',style='italic')
fig.savefig('work/figs/field.pdf');fig.savefig('work/figs/field.png',dpi=130)
