"""What a pair costs. The four forms with eight limbs, paired limbs in black; under each, how many clear figures of a kind have it, and how many the equation gives at the one cost found for that kind from all its limbs, six to twelve. usage: fig_cost.py [seed]"""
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
sd=int(sys.argv[1]) if len(sys.argv)>1 else 1;W0,H=141,63.4;fig=page(W0,H);ax=canvas(fig);X=[59,82.5,106,129.5];G='#7d7d7d'
for j,x in enumerate(X):
    best=None
    for z in range(400):
        g=throw(8,sd*1000+j*100+z,[.3,2,2,8][j],B=.05)
        if g is None or canon(g.tree())!=T8[j]: continue
        U=np.vstack([e[0] for e in g.E]);w=np.ptp(U,0);q=-abs(np.log(w[0]/w[1]/1.15))-.6*(g.B*0+0)
        if best is None or q>best[0]: best=(q,g)
    twotone(best[1],ax,x,H-11.5,19.5,sd*10+j)
y=H-26.4;ax.text(0,y,'eight limbs',fontsize=9.8,va='baseline',style='italic');ax.text(41,y,'a pair costs',fontsize=9.8,va='baseline',ha='right',style='italic')
for j,x in enumerate(X): ax.text(x,y,['two pairs','three pairs','three pairs','four pairs'][j],fontsize=9.8,ha='center',va='baseline',style='italic')
ax.plot([0,W0],[y-1.9]*2,color=INK,lw=.5)
for i,(n,q,k) in enumerate(J):
    q=q[(q.k_t33==8)&(q['c1.0']==q.cub_t33)];o=[int((q.cub_t33==f).sum()) for f in T8];b=cost(k);e=LAW[8]*np.exp(-b*P);e=e/e.sum()*len(q);y=H-33-5.4*i;ax.text(0,y,n,fontsize=9.8,va='baseline');ax.text(41,y,f'{b:.1f}'.replace('-','−').replace('0.','.'),fontsize=9.8,va='baseline',ha='right');print(n,len(q),o,np.round(e,1),round(b,2))
    for x,a,m in zip(X,o,e): ax.text(x-1.2,y,str(a),fontsize=9.8,ha='right',va='baseline',weight='semibold');ax.text(x+1.6,y,f'{m:.0f}',fontsize=9.8,ha='left',va='baseline',color=G,style='italic')
fig.savefig('work/figs/cost.pdf');fig.savefig('work/figs/cost.png',dpi=170)
