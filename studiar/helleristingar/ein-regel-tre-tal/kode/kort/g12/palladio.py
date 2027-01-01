"""Eleven villas by Palladio on their grids of rooms. In none of them does a room run right through the house from wall to wall, except along the axis (Stiny and Gips 1978). Under each: of 100 ways to divide its grid, with as many steps, how many keep that rule unasked. The shares add up to the number of villas that would have kept it by the count, and there the line stands. Grey: as many as that. Black: the rest."""
import sys,io,contextlib;sys.path[:0]=['work','palladio']
with contextlib.redirect_stdout(io.StringIO()):
    from eleven import *;import fig_villas as fv
from draw import *
from matplotlib.patches import Rectangle
def plan(ax,P,m,n,x,y,u,color,w):
    """rooms filled, walls white; x, y the lower left corner, u the side of a square of the grid"""
    fv.m=m;fv.n=n;o=fv.cells(P);add=lambda a,b,e,f:ax.add_patch(Rectangle((a,b),e,f,fc=color,ec=color,lw=.05,zorder=3))
    for (r,c),i in o.items():
        a=x+w/2+c*u;b=y+w/2+(n-1-r)*u;R_=o.get((r,c+1))==i;U_=o.get((r-1,c))==i;add(a,b,u-w,u-w)
        if R_: add(a+u-w,b,w,u-w)
        if U_: add(a,b+u-w,u-w,w)
        if R_ and U_ and o.get((r-1,c+1))==i: add(a+u-w,b+u-w,w,w)
Z=[]
for v,m,n,P in W:
    S,_=pool(P,m,n);T=sum(x for _,x in S);p=[sum(x for X,x in S if r(X,m,n))/T for r in (rule1,rule2)];assert rule1(P,m,n) and rule2(P,m,n);Z.append((p[0],v,m,n,P,p[1]))
Z.sort(key=lambda z:-z[0]);want=sum(z[0] for z in Z);print('rule 1: unasked %.1f of %d, rule 2: %.1f'%(want,len(Z),sum(z[5] for z in Z)));print([(z[1],round(100*z[0])) for z in Z])
W_=141.;gap=1.45;cells=sum(2*z[2]+1 for z in Z)+gap*(len(Z)-1);u=W_/cells;H=4*u+6.6;fig=page(W_,H);ax=canvas(fig);x=0.;N=round(want)
for i,(p,v,m,n,P,_) in enumerate(Z):
    w=(2*m+1)*u;plan(ax,P,m,n,x,5.2,u,GREY_ if i<N else INK,.34) if (GREY_:='#9d9d9d') else None;ax.text(x+w/2,.6,str(round(100*p)),fontsize=9.4,ha='center',va='baseline')
    if i==N: ax.plot([x-gap*u/2]*2,[0,H],color=INK,lw=.8)
    x+=w+gap*u
fig.savefig('g12/new/palladio.pdf');fig.savefig('g12/new/palladio.png',dpi=170);print('height',round(H,1),'mm, side of a square',round(u,2),'mm')
