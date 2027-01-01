"""Two flocks of people, each at the place its arms give it: up the page how high the arms are held, to the side how much higher one is than the other."""
import sys;sys.path.insert(0,'work')
sys.path.insert(0,'deep/people');from ink import *
H=pd.read_pickle('deep/people/people0.pkl');H=H[~H.bad&~H.id.isin(AVOID)].copy();H['m']=(H.bL+H.bR)/2;H['q']=H.bR-H.bL;N=int(sys.argv[1]) if len(sys.argv)>1 else 130;rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 3)
also_atlas();W,HH=141,178;fig=page(W,HH);ax=canvas(fig);z=7.;y0,y1=5,HH-10;pw=W/2
def spread(X,size,lo,hi,steps=2500):
    """moves the figures apart until hardly any touch, as little as needed"""
    X=X.copy();A=X.copy()
    for t in range(steps):
        d=X[:,None]-X[None];ox=size[:,0][:,None]/2+size[:,0][None]/2+.35-np.abs(d[...,0]);oy=size[:,1][:,None]/2+size[:,1][None]/2+.35-np.abs(d[...,1]);hit=(ox>0)&(oy>0);np.fill_diagonal(hit,False)
        sx=np.where(d[...,0]>=0,1,-1);sy=np.where(d[...,1]>=0,1,-1);usex=ox<oy;X[:,0]+=(hit*usex*ox*sx).sum(1)*.22;X[:,1]+=(hit*~usex*oy*sy).sum(1)*.22;X+=(A-X)*.008*(1-t/steps);X=np.clip(X,lo+size/2,hi-size/2)
    print('still touching',int(hit.sum()/2),'moved',np.abs(X-A).mean(0).round(1));return X
for p,(na,name) in enumerate(((False,'Outside Namibia'),(True,'The Brandberg'))):
    g=H[H.na==na];g=g.iloc[rng.permutation(len(g))[:N]];cx=pw*(p+.5);print(name,len(g),'agree',int(g.near.sum()))
    S=[];
    for i in g.id: X=np.vstack(outline(i));w,h=np.ptp(X,0);s=min(z/h,z*.95/w);S.append((s,w*s,h*s))
    S=np.array(S);pos=np.c_[cx+np.clip(g.q,-150,150)*(pw/2-4)/150,y0+(np.clip(g.m,18,162)-18)/144*(y1-y0)];pos=spread(pos,S[:,1:],np.array([pw*p+1.2,y0-4]),np.array([pw*(p+1)-1.2,y1+1.5]))
    for (x,y),(s,_,_),i,near in zip(pos,S,g.id,g.near): draw(ax,i,x,y,s,INK if near else '#a6a6a6')
    ax.text(cx,HH-1.2,name,ha='center',va='top',fontsize=10)
fig.savefig('deep/people/figs/mirror.pdf');fig.savefig('deep/people/figs/mirror.png',dpi=150)
