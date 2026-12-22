"""The space of figures. Three rules at the corners; every kind of figure is a point, by the shares of its clear figures that follow each rule. Lines: 95 of 100 resamplings, along the direction in which they spread most."""
import sys,json;sys.path.insert(0,'work')
import cv2
from base import *;from draw import *;from fig_ruler import shape,chair,glyph;from fig_grown import Grow,W as LW,resample,stroke
from matplotlib.transforms import Affine2D
class Ends(Grow):
    """a new limb goes on a limb, never on the body"""
    def add(s):
        r=s.r
        for _ in range(160):
            dg={}
            for _,u,v in s.E: dg[u]=dg.get(u,0)+1;dg[v]=dg.get(v,0)+1
            J=[j for j,(_,u,v) in enumerate(s.E) if min(dg[u],dg[v])==1];j=J[r.integers(len(J))];C,u,v=s.E[j];l=np.hypot(*np.diff(C,axis=0).T).sum()
            if l<3.4*LW: continue
            n=max(8,int(l/.006));C=resample(C,n);s.E[j]=(C,u,v);lo=int(np.ceil(1.6*LW/l*n));i=int(r.integers(lo,max(lo+1,n-lo)))
            if s.put(j,i,r.choice([-1,1]),r.normal(0,.28),float(np.clip(r.lognormal(np.log(.24),.42),.1,.5)),r.normal(0,.22)): return True
        return False
def throw(rule,seed,k):
    for t in range(40):
        f=(Twig if rule=='ends' else Grow)(np.random.default_rng([seed,t,17]),float(rule=='again'))
        if all(f.add() for _ in range(k-2)): return f
class Twig(Ends):
    """the same rule drawn as a twig: a limb forks above its middle, at a sharp angle, and the two arms are about as long"""
    def __init__(s,r,m):
        super().__init__(r,m);h=r.uniform(-.05,.05);y=np.linspace(-.42,.42,60);C=np.c_[h*(5.7*y*y-1),y];s.E=[(C,0,1)];s.hist=[C];s.n=2
    def add(s):
        r=s.r
        for _ in range(200):
            dg={}
            for _,u,v in s.E: dg[u]=dg.get(u,0)+1;dg[v]=dg.get(v,0)+1
            J=[j for j,(_,u,v) in enumerate(s.E) if min(dg[u],dg[v])==1];j=J[r.integers(len(J))];C,u,v=s.E[j]
            if dg[v]>1 or (dg[u]==1 and r.random()<.5): C=C[::-1];u,v=v,u                 # now from the foot u to the loose end v
            l=np.hypot(*np.diff(C,axis=0).T).sum()
            if l<4.2*LW: continue
            n=max(10,int(l/.006));C=resample(C,n);s.E[j]=(C,u,v);t=r.uniform(.3,.6) if dg[u]>1 else r.uniform(.6,.78);i=int(np.clip(t*n,np.ceil(1.6*LW/l*n),n-np.ceil(1.6*LW/l*n)))
            if s.put(j,i,r.choice([-1,1]),0.,1.,0.,twig=(l*(1-i/n)*r.uniform(.85,1.2),r.uniform(.6,.95))): return True
        return False
    def put(s,j,i,side,da,ln,b,twig=None):
        if twig: ln,a=twig;da=-(np.pi/2-a)*1.
        C,u,v=s.E[j];m=len(C);p=C[i];g=C[min(i+1,m-1)]-C[max(i-1,0)];th=np.arctan2(g[1],g[0]);N=stroke(p,th+side*a,ln,side*-.12);far=np.hypot(*(N-p).T)>2.2*LW
        if not far.any(): return False
        X=np.vstack([e[0] for e in s.E])
        if np.sqrt(((N[far][:,None]-X[None])**2).sum(-1)).min()<1.9*LW: return False
        q,t=s.n,s.n+1;s.n+=2;s.E.pop(j);s.E+=[(C[:i+1],u,q),(C[i:],q,v),(N,q,t)];s.hist.append(N);return True
def seeds(rule,k,n=3,N=900):
    """the most readable throws, each with a form of its own (the row has only one)"""
    o=[]
    for sd in range(N):
        f=throw(rule,sd,k)
        if f is None: continue
        w=np.ptp(np.vstack(f.hist),0);o.append((min(w)/max(w),sd,f.code()))
    o.sort(reverse=True);out=[];seen=set()
    for q,sd,c in o:
        if c in seen and rule!='again': continue
        seen.add(c);out.append(sd)
        if len(out)==n: return out
def put(ax,f,x,y,s,lw=.8,color=INK):
    X=np.vstack(f.hist);lo,hi=X.min(0),X.max(0);z=s/(hi-lo).max()
    for L in f.hist: q=(L-(lo+hi)/2)*z+[x,y];ax.plot(q[:,0],q[:,1],color=color,lw=lw,solid_capstyle='round',solid_joinstyle='round',zorder=3)
if __name__=='__main__':
    T=json.load(open('work/triangle.json'));D=pd.read_parquet('work/D.parquet').set_index('i');fn='work/triangle_seeds.json';S=json.load(open(fn)) if os.path.exists(fn) and '--new' not in sys.argv else {r:seeds(r,9) for r in ('ends','anywhere','again')};json.dump(S,open(fn,'w'));print(S)
    W_,H=141,146;fig=page(W_,H);ax=canvas(fig);side=108;x0=(W_-side)/2;y0=27;hh=side*np.sqrt(3)/2
    XY=lambda s:np.array([x0+side*(s[2]+s[1]/2),y0+hh*s[1]])
    for t in (.25,.5,.75):
        for a,b in (((1-t,t,0),(0,t,1-t)),((t,0,1-t),(t,1-t,0)),((0,1-t,t),(1-t,0,t))): p,q=XY(a),XY(b);ax.plot([p[0],q[0]],[p[1],q[1]],color=HAIR,lw=.4,zorder=0)
    P=np.array([XY(v) for v in ((1,0,0),(0,1,0),(0,0,1),(1,0,0))]);ax.plot(P[:,0],P[:,1],color=INK,lw=.7,zorder=1)
    for i,sd in enumerate(S['anywhere']): put(ax,throw('anywhere',sd,9),70.5+(i-1)*17,y0+hh+15.5,13.5)
    for i,sd in enumerate(S['ends']): put(ax,throw('ends',sd,9),x0-8+i*17-2,9,13.5)
    for i,sd in enumerate(S['again']): put(ax,throw('again',sd,9),x0+side+8-(2-i)*17+2,9,13.5)
    ax.text(70.5,y0+hh+3,'anywhere: the count',ha='center',va='bottom',fontsize=11,fontweight='bold');ax.text(1,y0-5.2,'at the ends',ha='left',va='center',fontsize=11,fontweight='bold');ax.text(W_-1,y0-5.2,'again: rows',ha='right',va='center',fontsize=11,fontweight='bold')
    RG=json.load(open('work/region.json'));edge=lambda y:x0+side/2*(y-y0)/hh
    for t in (.25,.5,.75): p=XY((1-t,t,0));ax.text(p[0]-1.6,p[1],f'{100*t:.0f}',ha='right',va='center',fontsize=8,color=MID)
    def mark(i,x,y,s=6.8):
        if isinstance(i,int): figure(ax,D.id[i],x,y,s)
        elif i=='blot':
            from others import blobs
            q,_=cv2.findContours(np.pad(blobs(1003,.45,12)[0],4),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);q=max(q,key=cv2.contourArea);shape(ax,[np.c_[q[:,0,0],-q[:,0,1]].astype(float)],x,y,s)
        elif i=='sketch':
            import pickle;K=pickle.load(open('work/stroke_pick.pkl','rb'));Tt=pd.read_pickle('work/stroke_table.pkl');w,d=K[[k for k in Tt.index if k in K][0]];Q=[np.c_[q[0],q[1]].astype(float)*[1,-1] for q in d];Z=np.vstack(Q);lo,hi=Z.min(0),Z.max(0);z=s/(hi-lo).max();[ax.plot(*(((q-(lo+hi)/2)*z+[x,y]).T),color=INK,lw=.8,solid_capstyle='round',zorder=3) for q in Q]
        elif i=='glyph': p=glyph('\U00013000');e=p.get_extents();z=s/max(e.width,e.height);ax.add_patch(PathPatch(p.transformed(Affine2D().translate(-(e.x0+e.x1)/2,-(e.y0+e.y1)/2).scale(z).translate(x,y)),facecolor=INK,edgecolor='none',zorder=3))
    # kind, label, figure, height of the label (None: the height of the dot), side: 1 right of the triangle, -1 left of it, 0 as given
    L=[('ships','Ships',63783,None,1),('goats','Goats, sheep, ibexes',39717,None,1),('geometric','Geometric signs',29390,-4.2,1),('four-legged','Other four-legged animals',40736,4.2,1),('people','People',25664,None,-1),('painted','Painted figures',74372,-2.4,-1),('blots','Blots','blot',2.4,-1),('sketches','Sketches\nof today','sketch',6.4,2),('signs','Hieroglyphs, icons','glyph',19.6,0),('mammals',None,None,0,0),('other animals',None,None,0,0),('chairs',None,None,0,0)]
    for k,t,i,dy,sd in L:
        r=RG[k];p=XY(r['share']);Q=np.array([XY(v) for v in r['region']]);v=np.linalg.svd(Q-Q.mean(0),full_matrices=False)[2][0];u=(Q-p)@v;yl=dy if sd==0 else p[1]+(dy or 0)
        for e in (Q[u<u.min()+1.2].mean(0),Q[u>u.max()-1.2].mean(0)): ax.plot([p[0],e[0]],[p[1],e[1]],color='#b3b3b3',lw=1.1,zorder=2,solid_capstyle='round')
        ax.plot(*p,'o',ms=5.6,color=INK,mec='white',mew=.6,zorder=6)
        if sd==1: X=2*70.5-edge(p[1])+(5 if dy else 3);ax.plot([p[0]+1.4,X-1],[p[1]+(.12*(dy or 0)),yl],color=INK,lw=.4,zorder=1.8);mark(i,X+3.4,yl);ax.text(X+8.2,yl,t,ha='left',va='center',fontsize=9.6)
        if sd==-1: X=edge(yl)-4;ax.plot([p[0]-1.4,X+1],[p[1]+.3*(dy or 0),yl],color=INK,lw=.4,zorder=1.8);mark(i,X-3.4,yl);ax.text(X-8.2,yl,t,ha='right',va='center',fontsize=9.6)
        if k=='sketches': X=2*70.5-edge(yl)+4.5;ax.plot([p[0]+1.3,X-1],[p[1]+.5,yl-.2],color=INK,lw=.4,zorder=1.8);mark(i,X+3.4,yl);ax.text(X+8.2,yl,t,ha='left',va='center',fontsize=9.6,linespacing=1.05)
        if k=='signs': mark(i,p[0]-9,yl);ax.text(p[0]-4.4,yl,t,ha='left',va='center',fontsize=9.6)
    ax.text(1,y0+13.5,'Real animals\nand chairs',ha='left',va='center',fontsize=9.6,linespacing=1.1);ax.plot([11,x0-.9],[y0+8.6,y0+1],color=INK,lw=.4)
    fig.savefig('work/figs/triangle.pdf');fig.savefig('work/figs/triangle.png',dpi=150)
