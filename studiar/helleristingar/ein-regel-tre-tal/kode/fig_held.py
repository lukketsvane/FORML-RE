"""What is held, and what is let go: six rows of real figures, black what the makers held on to, grey what they let go. The examples are chosen."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'tmp');sys.path.insert(0,'deep/rocks');sys.path.insert(0,'deep/goats');sys.path.insert(0,'deep/people');sys.path.insert(0,'deep/size');sys.path.insert(0,'deep/rings');sys.argv=['x']
import edges
from legs_black import *
from arms_black import man
import arms_black
from tool_black import A as SA,LM
LG='#b4b4b4';W,H=141,178;fig=page(W,H);ax=canvas(fig);y=[H]
def head(t): y[0]-=1.;ax.text(0,y[0],t,fontsize=10.4,va='top');y[0]-=5.6
def spread(ws,x0=0.,x1=W): g=(x1-x0-sum(ws))/(len(ws)-1);o=[];x=x0; [o.append(x+sum(ws[:i])+g*i) for i in range(len(ws))];return o
# ships, one rock, one scale
head('The ship holds the step from stroke to stroke. The length goes, and the crew goes with it.')
q=pd.read_parquet('deep/rocks/_g.parquet');K=['c56','c105','c157','c61'];X=[edges.level(next(q[(q.draw=='d06605e6')&q.id.str.endswith('-'+k)].itertuples())) for k in K];Z=[np.vstack(x).max(0) for x in X];c=(W-16.5)/sum(z[0] for z in Z);h=max(z[1] for z in Z)*c;y[0]-=h
for k,P,x in zip(K,X,spread([z[0]*c for z in Z])): edges.put(ax,P,x,y[0],c,LG);edges.put(ax,edges.ink(k,P),x,y[0],c,INK)
y[0]-=5.
# goats, one length of back
head('The goat holds the leg. The horn goes, and the mountain takes it.')
G=['kyzyl85-p053-01','kyzyl85-p090-54','manp7-t012-05','manp7-t015-11','osyan1981-w6-p187-05','osyan1981-w6-p180-13','syunik70-p102-03','syunik70-p181-26'];ALL=pd.read_pickle('deep/goats/both.pkl').id;G=[next(i for i in ALL if i.endswith(g)) for g in G];S=9.6;B=[np.vstack(inframe(f))*S for f in G];up=max(b[:,1].max() for b in B);dn=-min(b[:,1].min() for b in B);y[0]-=up;g=y[0]
ax.plot([0,W],[g,g],color=MID,lw=.3,zorder=1);ax.plot([0,W],[g-S/3]*2,color=MID,lw=.3,zorder=1);XS=spread([np.ptp(b[:,0]) for b in B],.3,W-.3)
for f,b,x in zip(G,B,XS): goat(ax,f,x-b[:,0].min(),g,S,light=LG)
for j,t in enumerate(('the Altai','the upper Indus','Geghama','Syunik')): ax.text((XS[2*j]+XS[2*j+1]+np.ptp(B[2*j+1][:,0]))/2,g-dn-1.2,t,fontsize=9,style='italic',ha='center',va='top')
y[0]-=dn+8.6
# people
head('The person holds two arms alike. The height goes free.')
T=pd.read_pickle('deep/people/both.pkl').drop_duplicates('id').set_index('id',drop=False);N=['shfa-134310-c1','manp10-t007-18','en-laxon-d9-p021-14','mazin86-p187-06','manp3-t006-04','manp7-t007-08','bom08-p375-13','manp3-t018-12','manp11-t069-09','manp3-t001-06'];N=[next(i for i in T.id if i.endswith(n)) for n in N];S=17.6;R=[T.loc[n] for n in N];w=[];
for r in R: v=np.ptp(np.vstack(outline(r.id)),0);w.append(v/v[1]*min(S,17.5*v[1]/v[0]))
y[0]-=S
for r,v,x in zip(R,w,spread([v[0] for v in w])): man(ax,r,x+v[0]/2,y[0]+v[1]/2,max(v),light=LG)
y[0]-=5.
# wheels
head('The wheel holds the cross. Thickness and roundness go free.')
import wheels_black as HW
Q=pd.read_pickle('deep/rings/wheels4.pkl');J=[18,46,61,117,154,222,188,253];c_=14.6;w=[]
for i in J: P=HW.cutw(Q.id[i]);w.append((P,np.ptp(np.vstack(P),0)))
y[0]-=c_
for (P,v),x in zip(w,spread([v[0]*c_ for _,v in w])):
    m=np.array([x+v[0]*c_/2,y[0]+c_/2]);ax.add_patch(PathPatch(compound([p*c_+m for p in P]),facecolor=LG,edgecolor='none',lw=0));ax.add_patch(PathPatch(compound([p*c_+m for p in HW.cross(P)]),facecolor=INK,edgecolor='none',lw=0,zorder=4))
y[0]-=5.
# rings
head('The ring holds its way, one in another or side by side. The number goes free.')
import rings_black as HR
L_,S_=pd.read_pickle('deep/rings/nl.pkl'),pd.read_pickle('deep/rings/ns.pkl');PICK=[('L',19),('L',69),('L',91),('L',97),('S',27),('S',64),('S',88),('S',102)];w=[]
for k,i in PICK: P=HR.cut((L_ if k=='L' else S_).iloc[i]);w.append((k,HR.comps(P),np.ptp(np.vstack(P),0)))
y[0]-=c_
for (k,C,v),x in zip(w,spread([v[0]*c_ for _,_,v in w])):
    m=np.array([x+v[0]*c_/2,y[0]+c_/2]);O=[z for z in C if z[1]>600]
    if k=='L': black=[len(O)-1,len(O)-2]
    else:
        inn=[i for i,z in enumerate(O) if z[0]>0];mid={i:O[i][2][0].mean(0) for i in inn};a,b=min(((i,j) for i in inn for j in inn if i<j),key=lambda t:np.hypot(*(mid[t[0]]-mid[t[1]]))+.25*np.hypot(*(mid[t[0]]+mid[t[1]])));black=[a,b]
    for i,z in enumerate(O): ax.add_patch(PathPatch(compound([p*c_+m for p in z[2]]),facecolor=INK if i in black else LG,edgecolor='none',lw=0))
y[0]-=5.
# the tool
head('The tool half holds its line. The size goes, and the small ones lose their limbs.')
def limbof(fid,way):
    a=LM[LM.id==fid].reset_index(drop=True);l=a[np.abs((a.dir-way+np.pi)%(2*np.pi)-np.pi)<np.radians(42)];l=l if len(l) else a;b=l.b/a.b.median();r=l.loc[np.abs(np.log(b)).idxmin()];return np.array([r.x-256/496,-(r.y-256/496)])
def tool(fid,x,y,S,way,tip=None):
    P=outline(fid);X=np.vstack(P);lo,hi=X.min(0),X.max(0);c,w=(lo+hi)/2,(hi-lo).max();F=Fig(photo(fid));t=limbof(fid,way) if tip is None else tip;F.draw(ax,x,y,w*S,[F.edge((t-c)/w)],own=[(p-c)/w for p in P],light=LG);return
PAIRS=[(271,np.pi/2,20.5),(250,-np.pi/2,26.),(45,np.pi/2,28.)];it=[]
for i,way,S in PAIRS:
    r=SA.loc[i];a=np.ptp(np.vstack(outline(r.l)),0);b=np.ptp(np.vstack(outline(r.s)),0);it+=[(r.l,way,a*S/a.max(),S/a.max()),(r.s,way,b/b.max()*S/r.R,S/r.R/b.max())];print(i,r.kind,r.kl,r.ks,round(r.R,2),r.rock)
h=max(z[2][1] for z in it);y[0]-=h
ws=[z[2][0] for z in it];XS=[];x=0;inner=3.2;G=(W-sum(ws)-3*inner)/2
for j,z in enumerate(it): tool(z[0],x+z[2][0]/2,y[0]+z[2][1]/2,z[3],z[1]);x+=z[2][0]+(inner if j%2==0 else G)
print('left at the foot',round(y[0],1));ax.set_xlim(0,W);ax.set_ylim(0,H);fig.savefig('work/figs/held.pdf');fig.savefig('work/figs/held.png',dpi=170)
