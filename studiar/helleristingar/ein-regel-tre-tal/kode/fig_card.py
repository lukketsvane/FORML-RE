"""How to read a figure. Above, one deer in four steps. Below, three more, each with its limbs numbered and its form beside it."""
import sys;sys.path.insert(0,'work')
from base import *;from axis import *;from axis import paths,polys,raster,Tree,body,SIZE,TAU
from final import S as SZ
import cut
def full(fid):
    """the middle line with every stub, before the stubs are gone"""
    im=raster([c for q in paths()[fid][1:] for c in polys(q)],SIZE);c=np.array([SIZE/2+12,SIZE/2+12]);q=lambda X:np.c_[(X[:,0]-c[0])/SZ,-(X[:,1]-c[1])/SZ];t=Tree(body(im,2)[0]);return [q(np.asarray(p,float)) for u,v,L,p in t.E.values()]
def number(ax,E,T,x,y,s,off=2.6,ms=4.4,fs=9.4):
    """the limbs numbered as you walk round the figure, from the lower left; the number stands straight out from the limb"""
    A={}
    for u,v,p,_ in E: A.setdefault(u,[]).append((v,p));A.setdefault(v,[]).append((u,p[::-1]))
    tip=[u for u in A if len(A[u])==1];at=lambda u:A[u][0][1][0];f=min(tip,key=lambda u:at(u)[0]+.5*at(u)[1]);o=[f]
    def go(u,back):
        if len(A[u])==1: o.append(u);return
        w=lambda e:np.arctan2(*(e[1][min(len(e[1])-1,6)]-e[1][0])[::-1]);z=w(next(e for e in A[u] if e[0]==back))
        for v,p in sorted((e for e in A[u] if e[0]!=back),key=lambda e:(w(e)-z)%(2*np.pi)): go(v,u)
    go(A[f][0][0],f)
    for n,u in enumerate(o): p=A[u][0][1];d=p[0]-p[min(len(p)-1,max(3,int(.07/np.hypot(*(p[1]-p[0])))))];d=d/np.hypot(*d);q=p[0]*s+[x,y];ax.plot(*q,'o',ms=ms,color=INK,mew=0,zorder=7);ax.text(q[0]+d[0]*off,q[1]+d[1]*off,str(n+1),fontsize=fs,ha='center',va='center',zorder=8)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');A=[int(a) for a in sys.argv[1:]] or [4990,37604,89079,74450];W,H=141,84;fig=page(W,H);ax=canvas(fig);s=31;X=[17,51.2,85.4,119.6];y=H-20.5;L=1.7
    fid=D.id[A[0]];figure(ax,fid,X[0],y,s);F=full(fid);E,T,J=tree_of(fid)
    for x in X[1:]: figure(ax,fid,x,y,s,color='#d6d6d6')
    for x in X[1:3]:
        for p in F: q=p*s+[x,y];ax.plot(q[:,0],q[:,1],color=INK,lw=L,solid_capstyle='round',zorder=4)
    kept=np.vstack([p for u,v,p,r in E])
    for p in F:
        d=np.sqrt(((p[:,None]-kept[None])**2).sum(-1)).min(1)
        if d.max()>.012: q=p*s+[X[2],y];ax.plot(q[:,0],q[:,1],color='#d6d6d6',lw=L+.9,zorder=5);ax.plot(q[:,0],q[:,1],color=INK,lw=1.1,zorder=6);m=q.mean(0);ax.plot(*m,'o',ms=11,mfc='none',mec=INK,mew=.9,zorder=7)
    axis(ax,fid,X[3],y,s,color=INK,lw=L);number(ax,E,T,X[3],y,s)
    for n,x in enumerate(X): ax.text(x-16.8,H-.4,str(n+1),fontsize=11,weight='semibold',va='top')
    for j,i in enumerate(A[1:]):
        fid=D.id[i];E,T,J=tree_of(fid);x=15.5+47.3*j;y=18.5;figure(ax,fid,x,y,27,color='#d6d6d6');axis(ax,fid,x,y,27,color=INK,lw=L);number(ax,E,T,x,y,27,off=2.5,ms=3.8,fs=8.8);cut.cut(ax,D.cub_t33[i],x+(24.6 if j==0 else 23),y,14.5 if j==0 else 15.5,s=3,spread=1.2,w=(.05,.06),bend=.35,rough=1.2);print(i,D.k_t33[i],D.mclass[i],D.technique[i],D.country[i])
    fig.savefig('work/figs/card.pdf');fig.savefig('work/figs/card.png',dpi=150)
