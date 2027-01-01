"""The four of the title page once more, small, with their limbs numbered along the line, and under each its form: one line, seven limbs. As deep/reach/fig_four.py, but the four stand with equal air between them, numbers counted in,
and a number that stood nearer to the next figure than to its own limb is pulled in. usage: four.py"""
import sys;sys.path.insert(0,'work')
from base import *;from draw import soft,outline,INK,page,canvas,plt,paths
from final import measure
from geom import polys,raster
import matplotlib.patheffects as pe
D=pd.read_parquet('work/D.parquet').set_index('i');I=[(63776,'Norway','Ystehedebruddene',32.6),(90311,'Armenia','Ukhtasar',30.8),(74450,'Namibia','Brandberg',35.6),(91833,'Australia','Port Hedland',30.8)]
OWN={('Namibia',3):(-1.,-.15,3.3),('Namibia',2):(-.12,1.,3.2),('Namibia',6):(.28,-1.,3.2),('Armenia',7):(.32,1.,3.1),('Namibia',5):(.45,-1.,3.),('Armenia',2):(1.,.62,3.2)}   # which way a number stands from its limb, where straight on is not good
W,H=141.,70.;Y=47.
def numbers(fid,c,s):
    """the seven tips along the line, as (number, x, y of the label), about the middle of the figure"""
    Q=[p for q in paths()[fid][1:] for p in polys(q)];f=raster(Q,512);t=measure(f)['m'][.033];N={int(n[0]):n[1:3] for n in t['N']};E=t['E'];A={}
    for a,b,_ in E: A.setdefault(int(a),[]).append(int(b));A.setdefault(int(b),[]).append(int(a))
    T=[u for u in A if len(A[u])==1];q=np.vstack(outline(fid));lo,hi=q.min(0),q.max(0);ys,xs=np.nonzero(f);bx=(xs.min(),xs.max(),ys.min(),ys.max())
    to=lambda p:np.array([s*(lo[0]+(p[0]-bx[0])/(bx[1]-bx[0])*(hi[0]-lo[0])),s*(hi[1]-(p[1]-bx[2])/(bx[3]-bx[2])*(hi[1]-lo[1]))])
    def far(u):
        d={u:0};p={u:None};st=[u]
        while st:
            v=st.pop()
            for w in A[v]:
                if w not in d: d[w]=d[v]+1;p[w]=v;st.append(w)
        return d,p
    d,_=far(T[0]);a=max(T,key=lambda u:d[u]);d,p=far(a);b=max(T,key=lambda u:d[u]);path=[b]
    while p[path[-1]] is not None: path.append(p[path[-1]])
    if to(N[path[0]])[0]>to(N[path[-1]])[0]: path=path[::-1]
    order=[path[0]]+[w for v in path[1:-1] for w in A[v] if w not in path]+[path[-1]]
    # of the two limbs at either end the outer one is counted first (or last)
    u=to(N[path[-2]])-to(N[path[1]]);out=lambda v:float(np.dot(to(N[v]),u))
    if out(order[0])>out(order[1]): order[:2]=order[:2][::-1]
    if out(order[-1])<out(order[-2]): order[-2:]=order[-2:][::-1]
    L=[]
    for n,u in enumerate(order,1):
        x=to(N[u]);v=np.array(OWN[(c,n)][:2]) if (c,n) in OWN else x-to(N[A[u][0]]);v=v/np.hypot(*v);L.append((n,*(x+v*OWN.get((c,n),(0,0,3.3))[2])))
    print(c,D.loc[[i for i,k,*_ in I if k==c][0]].site,'|',len(T),'limbs,',sum(len(v)>1 for v in A.values()),'joints');return L
if __name__=='__main__':
    fig=page(W,H);ax=canvas(fig);G=[]
    for i,c,pl,s in I:
        fid=D.loc[i].id;L=numbers(fid,c,s);X=np.vstack(outline(fid))*s;G.append((fid,c,pl,s,L,min(X[:,0].min(),min(l[1] for l in L)-.9),max(X[:,0].max(),max(l[1] for l in L)+.9)))
    gap=(W-sum(g[6]-g[5] for g in G))/3;x0=0;print('air between them %.1f mm'%gap)
    for fid,c,pl,s,L,a,b in G:
        x=x0-a;m=x0+(b-a)/2;x0+=b-a+gap;soft(ax,fid,x,Y,s,INK);[ax.text(x+u,Y+v,str(n),fontsize=10,ha='center',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=1.6,foreground='white')]) for n,u,v in L]
        m=x+(np.vstack(outline(fid))[:,0].min()+np.vstack(outline(fid))[:,0].max())/2*s
        ax.plot([m-11.5,m+11.5],[14.8]*2,color=INK,lw=1.4,solid_capstyle='round')
        for n in range(5): ax.plot([m-7.6+3.8*n]*2,[14.8,19.1 if n%2==0 else 10.5],color=INK,lw=1.4,solid_capstyle='round')
        ax.text(m,4.9,c,fontsize=10,ha='center',va='baseline');ax.text(m,1.,pl,fontsize=9,ha='center',va='baseline',style='italic');print(c,'middle %.1f'%m)
    fig.savefig('g12/new/four.pdf')
