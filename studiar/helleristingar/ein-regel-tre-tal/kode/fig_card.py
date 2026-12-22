"""Field card: how to read a figure, in four drawings."""
import sys;sys.path.insert(0,'work')
from base import *;from axis import *;from axis import paths,polys,raster,Tree,body,SIZE,TAU
from final import S as SZ
def full(fid):
    """the middle line with every stub, and what is left when the stubs are gone"""
    im=raster([c for q in paths()[fid][1:] for c in polys(q)],SIZE);c=np.array([SIZE/2+12,SIZE/2+12]);q=lambda X:np.c_[(X[:,0]-c[0])/SZ,-(X[:,1]-c[1])/SZ];t=Tree(body(im,2)[0]);A=[q(np.asarray(p,float)) for u,v,L,p in t.E.values()];return A
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');i=int(sys.argv[1]) if len(sys.argv)>1 else 4990;fid=D.id[i];W,H=141,37;fig=page(W,H);ax=canvas(fig);s=30;X=[17,53,89,124];y=17.5
    figure(ax,fid,X[0],y,s);A=full(fid);E,T,J=tree_of(fid)
    for x in X[1:]: figure(ax,fid,x,y,s,color='#d4d4d4')
    for x in X[1:3]:
        for p in A: q=p*s+[x,y];ax.plot(q[:,0],q[:,1],color=INK,lw=1.,solid_capstyle='round',zorder=4)
    kept=np.vstack([p for u,v,p,r in E])
    for p in A:
        d=np.sqrt(((p[:,None]-kept[None])**2).sum(-1)).min(1)
        if d.max()>.012: q=p*s+[X[2],y];ax.plot(q[:,0],q[:,1],color='#d4d4d4',lw=1.6,zorder=5);ax.plot(q[:,0],q[:,1],color=INK,lw=.8,zorder=6);m=q.mean(0);ax.plot(*m,'o',ms=9.5,mfc='none',mec=INK,mew=.6,zorder=7)
    axis(ax,fid,X[3],y,s,color=INK,lw=1.);c=np.mean(T,0)
    for n,p in enumerate(sorted(T,key=lambda p:np.arctan2(p[1]-c[1],p[0]-c[0]))): q=p*s+[X[3],y];u=(p-c)/np.hypot(*(p-c));ax.plot(*q,'o',ms=3.4,color=INK,mew=0,zorder=7);ax.text(q[0]+u[0]*2.4,q[1]+u[1]*2.4,str(n+1),fontsize=9,ha='center',va='center',zorder=8)
    for n,x in enumerate(X): ax.text(x-16.5,H-.4,str(n+1),fontsize=10.5,weight='semibold',va='top')
    fig.savefig('work/figs/card.pdf');fig.savefig('work/figs/card.png',dpi=150);print(D.k_t33[i],len(A),len(E))
