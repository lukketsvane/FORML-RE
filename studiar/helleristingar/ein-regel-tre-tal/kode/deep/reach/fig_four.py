"""The four of the title page once more, small, with their limbs numbered along the line, and under each its form: one line, seven limbs. python deep/reach/fig_four.py"""
import sys;sys.path.insert(0,'work')
from base import *;from axis import *;from draw import soft,outline,INK,MID,page,canvas,plt
import cv2
import matplotlib.patheffects as pe
from final import measure
from geom import polys,raster
from draw import paths
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');I=[(63776,'Norway'),(90311,'Armenia'),(74450,'Namibia'),(91833,'Australia')];W,H=141,66;fig=page(W,H);ax=canvas(fig);S=[34,32,37,32];X=[19.5,55.5,90,121]
    for (i,c),x,s in zip(I,X,S):
        r=D.loc[i];soft(ax,r.id,x,43,s,INK)
        P=paths()[r.id];Q=[p for q in P[1:] for p in polys(q)];m=measure(raster(Q,512));t=m['m'][.033];N={int(n[0]):n[1:3] for n in t['N']};E=t['E'];deg={}
        for a,b,_ in E: deg[int(a)]=deg.get(int(a),0)+1;deg[int(b)]=deg.get(int(b),0)+1
        T=[u for u in deg if deg[u]==1];print(c,r.id,len(T))
        # pixel frame of raster -> the page: longest side 496 px of 512, centred
        q=np.vstack(outline(r.id));lo,hi=q.min(0),q.max(0);f=raster(Q,512);ys,xs=np.nonzero(f);bx=(xs.min(),xs.max(),ys.min(),ys.max())
        to=lambda p:(x+s*(lo[0]+(p[0]-bx[0])/(bx[1]-bx[0])*(hi[0]-lo[0])),43+s*(hi[1]-(p[1]-bx[2])/(bx[3]-bx[2])*(hi[1]-lo[1])))
        A={};[A.setdefault(int(a),[]).append(int(b)) or A.setdefault(int(b),[]).append(int(a)) for a,b,_ in E]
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
        u=np.array(to(N[path[-2]]))-np.array(to(N[path[1]]));out=lambda v:float(np.dot(to(N[v]),u))
        if out(order[0])>out(order[1]): order[:2]=order[:2][::-1]
        if out(order[-1])<out(order[-2]): order[-2:]=order[-2:][::-1]
        for n,u in enumerate(order,1):
            xx,yy=to(N[u]);nb=to(N[A[u][0]]);v=np.array([xx-nb[0],yy-nb[1]]) if (c,n)!=('Namibia',3) else np.array([-1.,-.15]);v/=np.hypot(*v);ax.text(xx+v[0]*3.3,yy+v[1]*3.3,str(n),fontsize=10,ha='center',va='center',zorder=9,path_effects=[pe.withStroke(linewidth=2.2,foreground='white')])
        ax.plot([x-12,x+12],[11,11],color=INK,lw=1.4,solid_capstyle='round')
        for n in range(5): ax.plot([x-8+4*n]*2,[11,15.5 if n%2==0 else 6.5],color=INK,lw=1.4,solid_capstyle='round')
        ax.text(x,0.6,c,fontsize=9.5,ha='center',va='bottom',color=INK)
    fig.savefig('deep/reach/figs/four.pdf');fig.savefig('deep/reach/figs/four.png',dpi=130)
