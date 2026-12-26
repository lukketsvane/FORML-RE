"""Seven places. In the middle a painted runner with five limbs and the seven places for a sixth. Round it all 508 clear painted figures with six limbs, in seven equal slices of 73 seats: grey where all limbs stand in a row, black where they make three pairs. Below, the runner with the new limb on each of the seven places.
python v11/free/free_wheel.py [--new]   (--new packs the crowd again, half a minute)"""
import sys,os,pickle;sys.path[:0]=['v11/free','work']
from lib import *;from pack import *;from scipy.ndimage import gaussian_filter1d as gf
from form import canon
GREY='#9a9a9a';W,H=141,178;Q=pd.read_pickle('v11/Q.pkl');C=Q[(Q.k==6)&Q.technique.eq('painting')];B=C[C.pairs==3].sort_index();A=C[C.pairs==2].sample(frac=1,random_state=4);assert (len(C),len(B),len(A))==(508,76,432)
D=table();run=D.id[48455];assert clear(48455)
# three bold figures stand on the far side of the line
b=B.sort_values('i').id.tolist() if B.i.nunique()>1 else B.id.tolist();st=[40,45,64];rest=[f for n,f in enumerate(b) if n not in st];rest=[rest[i] for i in np.random.default_rng(8).permutation(len(rest))];ids=rest+[b[n] for n in st]+list(A.id)
fig=page(W,H);ax=canvas(fig);O=np.array([W/2,H-W/2-.3])
m=[5,5,6,7,8,9,10,11,12];R=69.8;r0=26.2;h=(R-r0)/9;GAP=1.3;S=[]          # nine rows of seats in every slice, 73 in all
for s in range(7):
    for q,c in enumerate(m): r=r0+h*(q+.5);g=np.degrees(GAP/r);w=(360/7-2*g)/c;S+=[(s,q,180/7-s*360/7-g-w*(j+.5),j,r) for j in range(c)]
over=[z for z in S if z[0]==1 and z[3]==0 and z[1] in (8,6,4)];black=[z for z in S if z[0]==0]+over
free=[z for z in S if z[0]==6 and z[3]==m[z[1]]-1 and z[1]<3];grey=[z for z in S if z not in black and z not in free];assert (len(S),len(black),len(grey))==(511,76,432)
def dp2(p,tol): return cv2.approxPolyDP((p*8192).astype(np.int32)[:,None],tol*8192,True)[:,0]/8192.
def shape(fid): o=[q for q in (dp2(p,.003) for p in melt(fid,N=700,least=.003)) if len(q)>=3 and abs(area(q))>.0006];c,b=frame(o);k=min(4.72/np.sqrt(b[0]*b[1]),5.9/b.max());return [(p-c)*k for p in o]
rng=np.random.default_rng(3);seat=black+[grey[i] for i in rng.permutation(len(grey))];SH=[shape(f) for f in ids]
sl=np.array([z[0] for z in seat]);X=np.array([sample(p,46) for p in SH]);up=np.radians(180/7-sl*360/7);lo=up-2*np.pi/7;nu=np.c_[np.sin(up),-np.cos(up)];nl=np.c_[-np.sin(lo),np.cos(lo)]
def wall(Z):
    r=np.hypot(Z[...,0],Z[...,1]);F=np.zeros((len(Z),2));i=np.arange(len(Z))
    for e,sg in ((r-R,-1),(r0-r,1)): j=e.argmax(1);F+=sg*Z[i,j]/r[i,j][:,None]*np.clip(e[i,j],0,None)[:,None]*.8
    for n in (nu,nl): F+=n*np.clip((GAP-np.einsum('nmk,nk->nm',Z,n)).max(1),0,None)[:,None]*.8
    return F
key='v11/free/tmp/free_wheel.pkl'
if os.path.exists(key) and '--new' not in sys.argv: pos=pickle.load(open(key,'rb'))
else:
    pos=np.array([[r*np.cos(np.radians(a)),r*np.sin(np.radians(a))] for _,_,a,_,r in seat]);pos,pr,mm=relax(X,pos,wall,8.5,want=.45,steps=260,home=.01);pickle.dump(pos,open(key,'wb'));print('nearest two figures',mm.min().round(2),'mm; closer than .2:',(mm<.2).sum())
for turn in range(12):      # whoever still stands too close to a neighbour becomes a little smaller
    T=[cKDTree(sample(P,260)+p) for P,p in zip(SH,pos)];near=[(a,b,T[a].query(T[b].data)[0].min()) for a,b in cKDTree(pos).query_pairs(8.5)];bad={x for a,b,d in near if d<.24 for x in (a,b)}
    if not bad: break
    for x in bad: SH[x]=[q*.96 for q in SH[x]]
print('nearest two figures',round(min(d for *_,d in near),2),'mm after',turn,'turns')
Z=np.array([sample(P,60) for P in SH])+pos[:,None];r=np.hypot(Z[...,0],Z[...,1]);print('hub and rim',r.min().round(1),r.max().round(1))
for P,p,n in zip(SH,pos,range(508)): ax.add_patch(PathPatch(solid([q+p+O for q in P]),facecolor=INK if n<76 else GREY,edgecolor='none',zorder=3))
# the runner
def even(p,sg=.007,n=2400):
    """a closed outline without the unevenness of the tracing"""
    q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=np.linspace(0,s[-1],n,endpoint=False);return np.c_[[gf(np.interp(t,s,q[:,i]),sg/(s[-1]/n),mode='wrap') for i in (0,1)]].T
P=[max(outline(run),key=lambda p:abs(area(p)))];SZ=40.;c,_=frame(P);o=O+[-.1,1.9];ax.add_patch(PathPatch(solid([(even(p)-c)*SZ+o for p in P]),facecolor=INK,edgecolor='none',zorder=4))
N,E=cells(run);deg={u:sum(u in (a,b) for a,b,_ in E) for u in N};ed=[(u,v) for u,v,_ in E];three=CODE[6][int(np.argmin(LAW[6]))]
def at(p,t): s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];return np.array([np.interp(t*s[-1],s,p[:,i]) for i in (0,1)])
def gives(n):
    """the form when the new limb grows on stretch n"""
    A={};u,v=ed[n]
    for a,b in ed[:n]+ed[n+1:]+[(u,'x'),('x',v),('x','new')]: A.setdefault(a,[]).append(b);A.setdefault(b,[]).append(a)
    return canon(A)
G=[]
for n,(u,v,p) in enumerate(E):
    if deg[u]==1: p=p[::-1];u,v=v,u
    G.append((at(p,.56 if deg[v]==1 else .5),gives(n)==three,p));ax.plot(*((G[-1][0]-c)*SZ+o),'o',ms=5.4,mfc=INK if G[-1][1] else '#bdbdbd',mec='white',mew=1.15,zorder=6)
assert sum(g[1] for g in G)==1
# the seven answers
goal=dict(leftleg=(-.46,-.16),rightleg=(.44,-.20),body=(-.24,-.10),chest=(-.17,-.01),leftarm=(-.20,.40),head=(-.17,.45),rightarm=(.37,.27))
name=lambda q:'head' if q[1]>.27 else ('leftleg' if q[0]<0 else 'rightleg') if q[1]<-.2 else 'leftarm' if q[0]<-.02 else 'rightarm' if q[0]>.13 else 'chest' if q[1]>.1 else 'body'
G={name(q):(q,l,p) for q,l,p in G};assert set(G)==set(goal);sz=16.4;pitch=19.9;x0=W/2-3*pitch-.3;yb=21.6
for n,a in enumerate(goal):
    q,l,_=G[a];col=INK if l else GREY;f=lambda z:(np.asarray(z)-c)*sz+[x0+n*pitch,yb]
    for _,_,p in G.values():
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.linspace(0,s[-1],40);z=np.c_[[gf(np.interp(t,s,p[:,i]),4,mode='nearest') for i in (0,1)]].T;z[0],z[-1]=p[0],p[-1];ax.plot(*f(z).T,color=col,lw=1.3,solid_capstyle='round',solid_joinstyle='round',zorder=3)
    ax.plot(*f([q,goal[a]]).T,color=col,lw=2.8,solid_capstyle='round',zorder=4)
ax.text(x0+2.5*pitch,5.4,'six places make a row',fontsize=11.5,ha='center',va='baseline',color='#757575');ax.text(W-1.4,5.4,'one makes three pairs',fontsize=11.5,ha='right',va='baseline')
for e in ('png','pdf'): fig.savefig(f'v11/free/free_wheel.{e}',dpi=200)
print('page',fig.get_size_inches()*25.4,'pdf',os.path.getsize('v11/free/free_wheel.pdf')//1000,'kB')
