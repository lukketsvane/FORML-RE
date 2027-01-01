"""Figure 1, a spread. Left: every way to draw six limbs, one limb at a time, 1, 3, 15 and 105. Right: every painted figure with six limbs whose joints are clear."""
import sys;sys.path.insert(0,'work')
import time
from base import *;from draw import *
from cut import trace,path as rough,seed
from fig_people import light,solid
B=.062;TOP=7.;RH=11.6;ROWS=15;WIDE=141;HIGH=TOP+ROWS*RH+1;GREY='#9d9d9d'
def rs(C,n):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,C[:,0]),np.interp(t,s,C[:,1])]
class Fig:
    """a figure as drawn: E stretches (curve, node, node), H the limbs in the order they came"""
    def __init__(s,E,H,nid): s.E,s.H,s.nid=E,H,nid;d={};[d.__setitem__(x,d.get(x,0)+1) for _,u,v in E for x in (u,v)];s.deg=d
    def add(s,j,r,L,tries=300):
        """a new limb on stretch j, where there is most room; the stretch it stands on is cut in two"""
        C,u,v=s.E[j];n=max(14,int(np.hypot(*np.diff(C,axis=0).T).sum()/.01));C=rs(C,n);X=np.vstack([rs(e[0],40) for e in s.E]);best=None
        for _ in range(tries):
            t=r.uniform(.28,.72);i=int(np.clip(t*n,3,n-4));p=C[i];g=C[i+2]-C[i-2];a=np.arctan2(g[1],g[0])+r.choice([-1,1])*np.pi/2+r.normal(0,.35);l=r.uniform(*L);b=r.normal(0,.24);z=np.linspace(0,1,18)[:,None];d=np.array([np.cos(a),np.sin(a)]);N=p+d*l*z+np.array([-d[1],d[0]])*b*l*z**2;far=np.hypot(*(N-p).T)>2.*B
            if not far.any(): continue
            D=np.sqrt(((N[far][:,None]-X[None])**2).sum(-1)).min();tip=np.sqrt(((X-N[-1])**2).sum(-1)).min();sp=np.ptp(np.vstack([X,N]),0)
            if D>1.75*B:
                sc=min(D,2.8*B)*4+min(tip,.3)*1.2+l*.5-.25*max(sp)-abs(t-.5)*.3
                if best is None or sc>best[0]: best=(sc,i,N)
        if best is None: return None
        _,i,N=best;q=s.nid;return Fig([e for k,e in enumerate(s.E) if k!=j]+[(C[:i+1],u,q),(C[i:],q,v),(N,q,q+1)],s.H+[N],q+2)
    def pairs(s):
        n={}
        for _,u,v in s.E:
            for a,b in ((u,v),(v,u)):
                if s.deg[a]==1: n[b]=n.get(b,0)+1
        return sum(x==2 for x in n.values())
def tree(sd):
    r=np.random.default_rng(sd);y=np.linspace(-.5,.5,40);C=np.c_[.07*np.sin(3.2*y+.4),y];a=Fig([(C,0,1)],[C],2);b=a.add(0,r,(.34,.46))
    if b is None: return
    L4=[b.add(j,r,(.32,.46)) for j in range(3)]
    if None in L4: return
    L5=[x.add(j,r,(.28,.44)) for x in L4 for j in range(5)]
    if None in L5: return
    G=[[y.add(j,r,(.24,.42)) for j in range(7)] for y in L5]
    if any(None in g for g in G): return
    return a,b,L4,L5,[sorted(g,key=Fig.pairs) for g in G]
def put(ax,f,x,y,size,s,color=GREY,new=True):
    """the figure cut out in one piece; the last limb laid over it, with a white edge"""
    r=np.random.default_rng(seed('ways',s));X=np.vstack(f.H);c=(X.min(0)+X.max(0))/2;w=np.ptp(X,0).max()+B;th=r.uniform(.85,1.2);H=[(0,0,C) for C in f.H]
    old,_,_,_=trace(H[:-1] if new else H,B*th,np.random.default_rng(seed('old',s)),N=700,rough=1.25,frame=(c,w));ax.add_patch(PathPatch(rough([p*size+[x,y] for p in old]),facecolor=color,edgecolor='none',lw=0,zorder=3))
    if new:
        N=H[-1][2];g=np.r_[0,np.cumsum(np.hypot(*np.diff(N,axis=0).T))];N=N[int(np.searchsorted(g,.42*B*th)):];n,_,_,_=trace([(0,0,N)],B*th*1.02,np.random.default_rng(seed('new',s)),N=700,rough=1.25,frame=(c,w));q=rough([p*size+[x,y] for p in n]);ax.add_patch(PathPatch(q,facecolor=color,edgecolor='white',lw=1.,joinstyle='round',zorder=4));ax.add_patch(PathPatch(q,facecolor=color,edgecolor='none',lw=0,zorder=5))
def ways():
    t=time.time();g=None;sd=6
    while g is None and time.time()-t<60: sd+=1;g=tree(sd)
    a,b,L4,L5,G=g;P=np.array([[f.pairs() for f in row] for row in G]);assert (P[:,:6]==2).all() and (P[:,6]==3).all();print('seed',sd,'on one line',(P==2).sum(),'three pairs',(P==3).sum())
    fig=page(WIDE,HIGH);ax=canvas(fig);Y=[HIGH-TOP-(i+.5)*RH for i in range(ROWS)];X=(5.3,19.,32.6);gx=41.4;cw=(WIDE-gx)/7
    for i,row in enumerate(G):
        for j,f in enumerate(row): put(ax,f,gx+(j+.5)*cw,Y[i],10.6,(i,j),GREY if j<6 else INK)
        put(ax,L5[i],X[2],Y[i],10.4,('five',i));ax.plot([X[1]+5.9,X[2]-5.7],[Y[5*(i//5)+2],Y[i]],color='#c4c4c4',lw=.35,zorder=1)
    for i,f in enumerate(L4): put(ax,f,X[1],Y[5*i+2],10.8,('four',i));ax.plot([X[0]+4.8,X[1]-5.7],[Y[7],Y[5*i+2]],color='#c4c4c4',lw=.35,zorder=1)
    put(ax,b,X[0],Y[7],10.8,'three');h=gx+6*cw;ax.plot([h,h],[0,HIGH-TOP+2.2],color=INK,lw=.5,zorder=6)
    for x,s in ((X[0],'three'),(X[1],'four'),(X[2],'five'),(gx+3*cw,'90 in a row')): ax.text(x,HIGH-TOP+3.4,s,fontsize=8.8,ha='center',va='baseline')
    ax.text(WIDE,HIGH-TOP+3.4,'15 in three pairs',fontsize=8.8,ha='right',va='baseline')
    fig.savefig('work/figs/ways.pdf');fig.savefig('work/figs/ways.png',dpi=200)
def everyone(R=24):
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.technique=='painting')&(D.k_t33==6)&(D['c1.0']==D.cub_t33)].copy();F=forms(6,True);three=F[int(np.argmin(LAW[6]))];E['g']=E.cub_t33==three
    A,C=E[~E.g].sample(frac=1,random_state=3),E[E.g].sample(frac=1,random_state=3);q=pd.concat([A,C]);n=len(q);cols=-(-n//R);cw=WIDE/cols;rh=(HIGH-TOP-.5)/R;fig=page(WIDE,HIGH);ax=canvas(fig)
    for k in range(n):
        c,row=divmod(k,R);f=q.iloc[k];P=light(f.id,.004,.0002);X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(cw*.98/(hi-lo)[0],rh*.93/(hi-lo)[1]);ax.add_patch(PathPatch(solid([(p-(lo+hi)/2)*s+[(c+.5)*cw,HIGH-TOP-(row+.5)*rh] for p in P]),facecolor=INK if f.g else GREY,edgecolor='none'))
    h=cw*n*6/7/R;ax.plot([h,h],[HIGH-TOP+.2,HIGH-TOP+2.2],color=INK,lw=.6,zorder=6);ax.text(cw*len(A)/R/2,HIGH-TOP+3.4,f'{len(A)} in a row',fontsize=8.8,ha='center',va='baseline');ax.text(WIDE,HIGH-TOP+3.4,f'{len(C)} in three pairs',fontsize=8.8,ha='right',va='baseline')
    fig.savefig('work/figs/everyone.pdf');fig.savefig('work/figs/everyone.png',dpi=200);print(n,len(A),len(C),cols,E.country.nunique(),'countries',(E.source+'|'+E.site).nunique(),'places')
if __name__=='__main__':
    if 'right' not in sys.argv: ways()
    everyone();print([os.path.getsize(f'work/figs/{f}.pdf')//1000 for f in ('ways','everyone')],'kB')
