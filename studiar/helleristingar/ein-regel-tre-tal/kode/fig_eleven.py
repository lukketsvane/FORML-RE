"""Three rules that Stiny and Gips read off Palladio's villas. Above: nine villas on the small grids and two on the larger one, with their names. Below, for each rule, a plan that breaks it (what breaks it in black) and a hundred blind draws of nine plans, each a dot over the number that keep the rule. The ring is Palladio."""
import sys,io,contextlib;sys.path.insert(0,'work')
with contextlib.redirect_stdout(io.StringIO()):
    from eleven import *;import fig_villas as fv
from draw import *
from matplotlib.patches import Circle,Rectangle
rng=np.random.default_rng(1978);Z=[]
for v,m,n,P in W[:9]: S,_=pool(P,m,n);w=np.array([x for _,x in S],float);Z.append((S,w/w.sum(),m,n))
draws=[[(S[rng.choice(len(S),p=p)][0],m,n) for S,p,m,n in Z] for _ in range(100)]
def plan(ax,P,m,n,x,y,u,color,wall,which=None,pale='#cdcdcd'):
    """u: the side of a square of the grid; which: the rooms in full colour, the others pale"""
    fv.m=m;fv.n=n;o=fv.cells(P);w=wall
    for (r,c),i in o.items():
        a=x+w/2+c*u;b=y+w/2+(n-1-r)*u;hue=color if which is None or any((r,c) in q for q in which) else pale;add=lambda a,b,e,f:ax.add_patch(Rectangle((a,b),e,f,fc=hue,ec=hue,lw=.05,zorder=3));R_=o.get((r,c+1))==i;U_=o.get((r-1,c))==i;add(a,b,u-w,u-w)
        if R_: add(a+u-w,b,w,u-w)
        if U_: add(a,b+u-w,u-w,w)
        if R_ and U_ and o.get((r-1,c+1))==i: add(a+u-w,b+u-w,w,w)
def through(P,m,n): return [x for x in rooms(P,m,n) if any(all((r,c) in x for c in range(2*m+1)) for r in range(n)) or any(all((r,c) in x for r in range(n)) for c in range(2*m+1) if c!=m)]
def larger(P,m,n): R=rooms(P,m,n);e=lambda x:(0,m) in x or (n-1,m) in x;s=min(len(x) for x in R if e(x));return [x for x in R if not e(x) and len(x)>s]
def alike(P,m,n):
    o={}
    for x in rooms(P,m,n):
        a=min(r for r,_ in x);b=min(c for _,c in x)
        for q in x: o[q]=(frozenset((r-a,c-b) for r,c in x),frozenset(x))
    return next(([o[q][1] for q in Q],(r+1,c+1)) for r in range(n-1) for c in range(2*m) for Q in [[(r,c),(r+1,c),(r,c+1),(r+1,c+1)]] if len({o[q][0] for q in Q})==1)
W_=141;H=153.;fig=page(W_,H);ax=canvas(fig);u=3.9;wall=.62;A=W[:6],W[6:]
for k,(row,xs) in enumerate(((W[:6],[1.9,16.6,41,65.4,89.8,121.5]),(W[6:],[0,24.2,48.4,97.3,121.5]))):
    for (v,m,n,P),x in zip(row,xs):
        if k==0 and v!='Angarano': x=18.4+(W_-18.4-19.5)*(xs.index(x)-1)/4
        y=H-3*u-(0 if k==0 else 3*u+8.6)-(u if n==4 else 0);plan(ax,P,m,n,x,y+(u*0),u,INK,wall);ax.text(x+(2*m+1)*u/2,y-1.1,v,fontsize=9.2,ha='center',va='top')
top=H-6*u-u-8.6-13.4;HR=35.6
for i,t in enumerate(('No room runs right through the house, except along the axis','No room is larger than those at the two ends of the axis','Four squares that meet never all lie in rooms of one shape')):
    y=top-HR*i;ax.plot([0,W_],[y+5.6]*2,color=INK,lw=.35);ax.text(0,y,str(i+1),fontsize=10.5,va='center',weight='semibold');ax.text(4.5,y,t,fontsize=9.8,va='center')
    if i<2:
        S,p,m,n=Z[[1,7][i]];bad=[P for P,_ in S if not RULES[i](P,m,n) and all(RULES[j](P,m,n) for j in range(3) if j!=i)];P=sorted(bad,key=lambda P:(-dict(S)[P],sorted(map(sorted,P))))[0];Q=(through,larger)[i](P,m,n);name=None
    else: name,m,n,P=W[10];Q,c=alike(P,m,n);print('four that meet',c)
    v=4.7;h=n*v;y0=y-(22.6 if i<2 else 23.2);plan(ax,P,m,n,1,y0,v,INK,.75,which=Q)
    if name: ax.text(1+(2*m+1)*v/2,y0-1.1,name,fontsize=9.2,ha='center',va='top');ax.add_patch(Circle((1+c[1]*v,y0+(n-c[0])*v),1.05,facecolor='white',edgecolor=INK,lw=.9,zorder=9))
    K=[sum(RULES[i](P,m,n) for P,m,n in d) for d in draws];b=y-23.6;x0=36;cw=(W_-x0)/10
    for c in range(10):
        x=x0+(c+.5)*cw;N=K.count(c)
        for q in range(N): r=q//5;wide=min(5,N-5*r);ax.add_patch(Circle((x+(q%5-(wide-1)/2)*1.78,b+1+r*1.78),.76,facecolor='#8a8a8a',edgecolor='none'))
        ax.text(x,b-1.3,str(c),fontsize=9,ha='center',va='top',fontweight='bold' if c==9 else 'normal')
    ax.add_patch(Circle((x0+9.5*cw,b+3.4),4.6,fill=False,edgecolor=INK,lw=1.1));print('rule',i+1,'draws',{c:K.count(c) for c in range(10) if K.count(c)})
fig.savefig('work/figs/eleven.pdf');fig.savefig('work/figs/eleven.png',dpi=150)
