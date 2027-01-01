"""Clear, and in doubt. Left, a ship, a goat and a person whose joints all stand apart; right, three whose joints crowd, so that nobody can say which comes first. The crowded joints are ringed. usage: fig_clear.py [six row numbers]"""
import sys;sys.path.insert(0,'work')
from base import *;from axis import *;from axis import paths,polys,raster,Tree,body,SIZE,TAU
from core import cluster
def crowded(fid):
    """middle line, and the joints that lie within one breadth of each other"""
    t=Tree(body(raster([c for q in paths()[fid][1:] for c in polys(q)],SIZE),2)[0]);t.prune(TAU*S,1.);c=SIZE/2+12;q=lambda X:np.c_[(np.atleast_2d(X)[:,0]-c)/S,-(np.atleast_2d(X)[:,1]-c)/S]
    ks=[u for u in t.inc if t.inc[u]];N=np.array([[u,*t.N[u]] for u in ks],np.float32);E=np.array([[e[0],e[1],e[2]] for e in t.E.values()],np.float32);of=cluster(N,E,1.);G={}
    for u,a in of.items(): G.setdefault(a,[]).append(q(np.asarray(t.N[u],float)[:2])[0])
    return [q(np.asarray(p,float)) for u,v,L,p in t.E.values()],[np.array(g) for g in G.values() if len(g)>1]
def one(ax,fid,x,y,s):
    P,G=crowded(fid);figure(ax,fid,x,y,s,color='#d6d6d6')
    for p in P: p=p*s+[x,y];ax.plot(p[:,0],p[:,1],color=INK,lw=1.7,solid_capstyle='round',solid_joinstyle='round',zorder=4)
    for g in G: g=g*s+[x,y];m=(g.min(0)+g.max(0))/2;r=max(1.75,np.hypot(*(g-m).T).max()+1.1);ax.add_patch(__import__('matplotlib.patches',fromlist=['Circle']).Circle(m,r,fc='none',ec=INK,lw=.9,zorder=7))
    return len(G)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i')
    if len(sys.argv)==2:   # a sheet to choose from
        U=D[usable(D)&~D.dup&D.k_t33.between(7,9)];sd=int(sys.argv[1]);W,H=250,190;fig=page(W,H);ax=canvas(fig);cl=U['c1.0']==U.cub_t33;j=0
        for r,(m,want) in enumerate((m,w) for w in (True,False) for m in ('bronze_age_ship','caprid','anthropomorph')):
            q=U[(U.catalogue if 'catalogue' in U else U.mclass).eq(m)&(cl==want)&(U.share>=.97)&(U.holes<=1)].sample(9,random_state=sd)
            for n,(i,f) in enumerate(q.iterrows()): one(ax,f.id,14+27*n,H-16-31*r,24);ax.text(14+27*n,H-31-31*r,str(i),fontsize=8,ha='center')
        fig.savefig('work/figs/_clear_sheet.png',dpi=110);sys.exit()
    A=[int(a) for a in sys.argv[1:]] or [2054,34674,56540,5682,34673,27223];W,H=141,33.5;fig=page(W,H);ax=canvas(fig);X=[12.4,35.4,57,85.2,109,129.6]
    for x,i in zip(X,A): n=one(ax,D.id[i],x,13.2,22.4);print(i,D.mclass[i],D.k_t33[i],D.country[i],D.site[i],'rings',n)
    ax.plot([70.5]*2,[1,H-1],color='#8a8a8a',lw=.45);ax.text(0,H-.4,'clear',fontsize=9.8,style='italic',va='top');ax.text(74.4,H-.4,'in doubt',fontsize=9.8,style='italic',va='top');fig.savefig('work/figs/clear.pdf');fig.savefig('work/figs/clear.png',dpi=170)
