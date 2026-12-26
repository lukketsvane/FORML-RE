"""What a pair costs. The four forms with eight limbs, paired limbs in black; under each, every clear figure of a kind that has it, how many they are, and how many the equation gives at the one cost found for that kind from all its limbs, six to twelve. usage: fig_cost.py [seed]"""
import sys,json;sys.path.insert(0,'work')
from openw import *
from fig_places import *
def inpairs(s):
    """the limbs that sit in pairs, from the joint out"""
    A=s.tree();tip=lambda u:len(A[u])==1;o=[]
    for C,u,v in s.E:
        for t,q,X in ((u,v,C[::-1]),(v,u,C)):
            if tip(t) and any(tip(x) for x in A[q] if x!=t): o.append(X)
    return o
def twotone(g,ax,x,y,size,sd=0,frame=None,rough=1.2,N=700,grey='#b4b4b4',thick=1.):
    c,w=frame or g.box();g.show(ax,x,y,size,sd,frame=(c,w),color=grey,rough=rough,N=N,thick=thick)
    P=trace([(0,0,C) for C in inpairs(g)],g.B*thick*1.04,np.random.default_rng(seed(sd,'pairs')),N=N,rough=rough,frame=(c,w))[0];ax.add_patch(PathPatch(path([p*size+[x,y] for p in P]),facecolor=INK,edgecolor='none',zorder=4))
E,M,C,S,Z=sets();c=E.mclass;R=json.load(open('work/weight.json'));cost=lambda n:-np.log(R[n]['tilt'])
J=[('Ships',E[c=='bronze_age_ship'],'ships'),('Goats',E[c=='caprid'],'goats'),('Other four-legged',E[c=='quadruped_other'],'four-legged'),('Painted figures',E[E.technique=='painting'],'painted'),('People',E[c=='anthropomorph'],'people'),('Real mammals',M[M.set.str.contains('mammal')],'mammals')];T8=CODE[8];P=PAIR[8]
from fig_people import tiny
from fig_globe import beast
sd=int(sys.argv[1]) if len(sys.argv)>1 else 1;W0,H=141,161.4;fig=page(W0,H);ax=canvas(fig);G='#7d7d7d';NC=[17,6,6,4];cw=3.52;ch=3.24;GAP=5.2;X0=[17.4]
for c in NC[:-1]: X0.append(X0[-1]+c*cw+2.4)
for j in range(4):
    best=None;x=X0[j]+NC[j]*cw/2
    for z in range(400):
        g=throw(8,sd*1000+j*100+z,[.3,2,2,8][j],B=.05)
        if g is None or canon(g.tree())!=T8[j]: continue
        U=np.vstack([e[0] for e in g.E]);w=np.ptp(U,0);q=-abs(np.log(w[0]/w[1]/1.15))
        if best is None or q>best[0]: best=(q,g)
    twotone(best[1],ax,x,H-6.6,12.8,sd*10+j)
ax.text(0,H-12.2,'a pair\ncosts',fontsize=9.6,va='bottom',style='italic',color=G,linespacing=1.02);y=H-15.8;seen=set();r=np.random.default_rng(sd)
for i,(n,q,k) in enumerate(J):
    q=q[(q.k_t33==8)&(q['c1.0']==q.cub_t33)].copy();q['id']=q['key'] if 'key' in q and 'id' not in q else q['id'];o=[int((q.cub_t33==f).sum()) for f in T8];b=cost(k);e=LAW[8]*np.exp(-b*P);e=e/e.sum()*len(q);rows=max([-(-a//c) for a,c in zip(o,NC)]+[1]);ax.plot([0,W0],[y+2.3]*2,color='#b0b0b0',lw=.4)
    ax.text(0,y-1.6,n.replace('Other four-legged','Other\nfour-legged').replace('Painted figures','Painted\nfigures').replace('Real mammals','Real\nmammals'),fontsize=9.6,va='top',linespacing=1.02);nl=2 if n in ('Other four-legged','Painted figures','Real mammals') else 1;ax.text(0,y-1.9-3.75*nl,f'{b:.1f}'.replace('-','−').replace('0.','.'),fontsize=9.6,va='top',style='italic',color=G);seen|=set(q.id.astype(str));print(n,len(q),o,np.round(e,1),round(b,2),'rows',rows)
    for j,f in enumerate(T8):
        I=q[q.cub_t33==f].id.tolist();r.shuffle(I);ax.text(X0[j]+.3,y-.2,str(o[j]),fontsize=9.6,ha='left',va='center',weight='semibold');ax.text(X0[j]+(8.2 if o[j]>99 else 6.4 if o[j]>9 else 4.6),y-.2,f'{e[j]:.0f}',fontsize=9.6,ha='left',va='center',color=G,style='italic')
        for m,d in enumerate(I):
            u,v=X0[j]+cw*(m%NC[j]+.5),y-GAP+1.2-ch*(m//NC[j])
            if n=="Real mammals": beast(ax,d,u,v,3.7,INK if j else "#8f8f8f")
            else: tiny(ax,d,u,v,cw*.88,ch*.88,INK if j else '#8f8f8f')
    y-=GAP+ch*rows+.55
print('different figures',len(seen),'| left at the foot',round(y,1));fig.savefig('work/figs/cost.pdf');fig.savefig('work/figs/cost.png',dpi=170)
