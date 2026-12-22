"""All 210 plans on the grid of five by three, by the number of rules used. In each group those come first that keep Stiny and Gips's second rule, most ways first. Black: the plans of Palladio's eight villas."""
import sys,json;sys.path.insert(0,'palladio');sys.path.insert(0,'work')
from villas2 import *
from provisos import rule2
from draw import *
from matplotlib.patches import Rectangle
from collections import Counter
def cells(P):
    """the whole plan, mirrored: {cell: room}"""
    o={}
    for i,x in enumerate(P):
        ax_=any(c==m for _,c in x)
        for r,c in x: o[(r,c)]=i;o[(r,2*m-c)]=i if ax_ else 100+i
    return o
def plan(ax,P,x,y,w,h,color,wall):
    """rooms as filled shapes, walls left white; x, y the lower left corner; row 0 at the back, on top"""
    o=cells(P);cw=(w-wall)/(2*m+1);ch=(h-wall)/n
    for (r,c),i in o.items():
        a=x+wall+c*cw;b=y+wall+(n-1-r)*ch;R_=o.get((r,c+1))==i;U_=o.get((r-1,c))==i;add=lambda a,b,u,v:ax.add_patch(Rectangle((a,b),u,v,fc=color,ec=color,lw=.05,zorder=3))
        add(a,b,cw-wall,ch-wall)
        if R_: add(a+cw-wall,b,wall,ch-wall)
        if U_: add(a,b+ch-wall,cw-wall,wall)
        if R_ and U_ and o.get((r-1,c+1))==i: add(a+cw-wall,b+ch-wall,wall,wall)
if __name__=='__main__':
    name=defaultdict(list)
    for v in V: name[of(v)].append(v)
    keeps=lambda z:rule2(z[0],m,n)
    for s in sorted(L): print(s,'keep the second rule',sum(map(keeps,L[s])),'of',len(L[s]))
    WORD={1:'One rule',2:'Two rules',3:'Three rules',4:'Four rules',5:'Five rules'};n_=lambda x:f'{x:,}'.replace(',','\u2009')
    W_=141;pw,ph=8.55,5.7;gx=(W_-14*pw)/13;row=9.1;head=6.9
    order=lambda z:(not keeps(z),-z[1],{'R':0,'T':1,'I':2,'+':3}[z[2]],-len(z[0]),sorted(map(sorted,z[0])))
    lay=[]
    def place(s,x0col,Y):
        A=sorted(L[s],key=order);lay.append(('head',s,x0col,Y,len(A),sum(z[1] for z in A)));Y+=head;c=x0col
        for z in A:
            if c==14: c=0;Y+=row
            lay.append(('plan',z,c,Y));c+=1
        return Y+row
    # the first two groups share a row of headings
    y1=place(1,0,0);y2=place(2,2,0);Y=max(y1,y2)+1.2
    for s in (3,4,5): Y=place(s,0,Y)+1.2
    H=Y-1;fig=page(W_,H);ax=canvas(fig)
    for e in lay:
        if e[0]=='head': _,s,c,Y,k,w=e;ax.text(c*(pw+gx),H-Y-3.4,WORD[s],fontsize=9.6,fontweight='bold',va='center');ax.text(c*(pw+gx)+(17.5 if s==1 else 19.5 if s in(3,5) else 18.5),H-Y-3.4,('' if s==1 else f'{k} plans, {n_(w)} ways'),fontsize=9.6,va='center')
        else:
            _,z,c,Y=e;v=name.get(z[0]);x=c*(pw+gx);plan(ax,z[0],x,H-Y-ph,pw,ph,INK if v else '#9c9c9c' if keeps(z) else '#dcdcdc',.55)
            if v: ax.text(x if c==0 else x+pw/2,H-Y-ph-.35,', '.join(v),fontsize=7.4,ha='left' if c==0 else 'center',va='top')
    fig.savefig('work/figs/villas.pdf');fig.savefig('work/figs/villas.png',dpi=150);print('height',H)
