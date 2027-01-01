"""One form, on the whole earth. Clear figures with seven limbs in a row, at most MOST from one country, by lot, each as near its place as there is room, over two pages. python deep/reach/fig_earth.py"""
import json
from lib import *
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch
W,H=300.,168.;GUT=5.;MOST=24;LAT=(-47,75);GAP=.9   # two pages of 150 mm; no figure nearer the fold than GUT
sy=lambda b:np.sin(np.radians(np.asarray(b,float)))*.55+np.radians(np.asarray(b,float))*.45
def P(lon,lat): return W/2+(np.asarray(lon,float)-30)*.945,4+(sy(lat)-sy(LAT[0]))/(sy(LAT[1])-sy(LAT[0]))*(H-8)
def land(ax,color):
    T=json.load(open('atlas/package/land-110m.json'));k,o=T['transform']['scale'],T['transform']['translate'];A=[np.cumsum(np.array(a,float),0)*k+o for a in T['arcs']];ring=lambda r:np.vstack([A[a] if a>=0 else A[~a][::-1] for a in r])
    def pol(g): return [p for q in g['geometries'] for p in pol(q)] if g['type']=='GeometryCollection' else ([g['arcs']] if g['type']=='Polygon' else list(g['arcs']))
    for p in pol(T['objects']['land']):
        V,K=[],[]
        for r in p:
            q=ring(r)
            if q[:,1].max()<-58: continue
            L=q[:,0];L=np.where(L<-150,L+360,L) if np.ptp(L)>300 else L;x,y=P(L,np.clip(q[:,1],-60,83));V+=list(zip(x,y));K+=[MP.MOVETO]+[MP.LINETO]*(len(x)-2)+[MP.CLOSEPOLY]
        if V: ax.add_patch(PathPatch(MP(V,K),facecolor=color,edgecolor='none',zorder=1))
def settle(x,y,w,h,cx=7.7,cy=6.4,n=500,seed=0):
    """first each to a cell of a grid, so that all together move as little as can be; then boxes that still touch are pushed off each other and off the fold, and all are drawn a little to their place"""
    from scipy.optimize import linear_sum_assignment
    gx,gy=np.meshgrid(np.arange(cx/2,W,cx),np.arange(cy/2,H,cy));gx=gx+(np.arange(gx.shape[0])%2)[:,None]*cx/2;C=np.c_[gx.ravel(),gy.ravel()];C=C[(C[:,0]<W-3)&(C[:,1]<H-3)&(abs(C[:,0]-W/2)>GUT+3.4)];t=np.c_[x,y];C=C[(np.hypot(*(C[:,None]-t[None]).transpose(2,0,1)).min(1)<45)];side=np.where(x<W/2,-1,1);D=((t[:,None]-C[None])**2).sum(2)+1e5*((C[None,:,0]<W/2)!=(side<0)[:,None]);a,b=linear_sum_assignment(D);p=C[b[np.argsort(a)]].copy();r=np.random.default_rng(seed);p+=r.normal(0,.35,p.shape);bw=(w[:,None]+w[None])/2+GAP;bh=(h[:,None]+h[None])/2+GAP;q=p.copy()
    for i in range(n):
        d=p[:,None]-p[None];ox=bw-abs(d[...,0]);oy=bh-abs(d[...,1]);hit=(ox>0)&(oy>0);np.fill_diagonal(hit,False);u=d/np.maximum(np.hypot(d[...,0],d[...,1]),1e-6)[...,None];m=np.where(hit,np.minimum(ox,oy),0)[...,None];p+=.35*(u*m).sum(1)+.01*(1-i/n)*(q-p)
        p[:,0]=np.where(side<0,np.clip(p[:,0],w/2+1,W/2-GUT-w/2),np.clip(p[:,0],W/2+GUT+w/2,W-1-w/2));p[:,1]=np.clip(p[:,1],h/2+1,H-1-h/2)
    print('still touching',(hit.sum()//2),'| moved, middle one',np.median(np.hypot(*(p-t).T)).round(1),'mm');return p
if __name__=='__main__':
    d=everything();d=d[d.ok&d.clear&(d.k==7)&d.row&d.lat.notna()];print(len(d),'clear figures with this form and a place,',d.country.nunique(),'countries');d=d[~d.id.isin(AVOID)&(d.solid|(d.technique=='painting'))].sample(frac=1,random_state=4);d=d[d.groupby('country').cumcount()<MOST].reset_index(drop=True);also_atlas();x,y=P(d.lon,d.lat)
    B=np.array([np.ptp(np.vstack(outline(i)),0) for i in d.id]);s=np.minimum(5.9/np.sqrt(B[:,0]*B[:,1]),9.4);w,h=B[:,0]*s,B[:,1]*s;p=settle(x,y,w,h);print(len(d),'drawn,',d.country.nunique(),'countries',d.country.value_counts().to_dict())
    d['x'],d['y'],d['s']=p[:,0],p[:,1],s;d[['id','k','mclass','country','lat','lon','x','y','s']].to_csv('deep/reach/earth.csv',index=False)
    fig=page(W,H);ax=canvas(fig);land(ax,'#ebebeb')
    for r in d.itertuples(): soft(ax,r.id,r.x,r.y,r.s)
    fig.savefig('deep/reach/figs/earth.png',dpi=130);plt.close(fig)
    for side in (0,1):
        fig=page(150,H);ax=canvas(fig);ax.set_xlim(150*side,150+150*side);land(ax,'#ebebeb')
        for r in d.itertuples():
            if (r.x>W/2)==side: soft(ax,r.id,r.x,r.y,r.s)
        fig.savefig(f"deep/reach/figs/earth_{'right' if side else 'left'}.pdf")
