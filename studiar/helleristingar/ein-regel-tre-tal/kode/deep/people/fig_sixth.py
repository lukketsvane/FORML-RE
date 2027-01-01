"""A hundred people with a sixth limb from everywhere else and a hundred from Namibia, by where it sits: the body grey, the sixth limb black."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
from ink import *
from matplotlib.lines import Line2D
H=pd.read_pickle('deep/people/people0.pkl');H=H[(H.k==6)&~H.bad&~H.id.isin(AVOID)].copy();rng=np.random.default_rng(5);DROP=set(open('deep/people/drop_six.txt').read().split()) if os.path.exists('deep/people/drop_six.txt') else set();H=H[~H.id.isin(DROP)]
also_atlas();H=H[[hollow(i)>=.45 for i in H.id]]
ORD=[('head','on the head'),('arm','in the hand or on the arm'),('side','at the side'),('hip','at the hip'),('between','between the legs'),('leg','on a leg')];C=10;W,HH=141,178
def hundred(g):
    """a hundred of them, each seat with its own share"""
    n=g.seat.value_counts().reindex([a for a,_ in ORD]).fillna(0);t=n/n.sum()*100;f=np.floor(t).astype(int);r=(t-f).sort_values(ascending=False).index[:100-f.sum()];f[r]+=1;return {a:g[g.seat==a].sample(min(f[a],int(n[a])),random_state=2) for a in f.index},f
A,fa=hundred(H[~H.na]);B,fb=hundred(H[H.na]);print(fa.to_dict(),fb.to_dict(),{a:(len(A[a]),len(B[a])) for a in A})
L={a:int(max(np.ceil(len(A[a])/C),np.ceil(len(B[a])/C))) for a,_ in ORD};top=6;gap=4.4;ch=(HH-top-gap*len(ORD))/sum(L.values());cw=(W-5)/2/C;print(L,ch,cw)
also_atlas();fig=page(W,HH);ax=canvas(fig);ax.text(cw*C/2,HH-.4,'Outside Namibia',ha='center',va='top',fontsize=10);ax.text(W-cw*C/2,HH-.4,'The Brandberg',ha='center',va='top',fontsize=10);y=HH-top
def one(r,x,yy):
    P=outline(r.id);X=np.vstack(P);w,h=np.ptp(X,0);s=min(cw*.99/w,ch*.95/h);draw(ax,r.id,x,yy,s,'#bdbdbd')
    l=r.lines[int(r.e0)];q=np.c_[x+(l[:,0]-256/496)*s,yy-(l[:,1]-256/496)*s]
    clip=compound([p*s+[x,yy] for p in P]) if hollow(r.id)>=.45 else None
    lw=max(LW.get((r.id,int(r.e0)),.05)*s*1.5,.55)/25.4*72;a=ax.plot(q[:,0],q[:,1],color=INK,lw=lw,solid_capstyle='projecting',solid_joinstyle='round',zorder=5)[0]
    if clip is not None: a.set_clip_path(clip,ax.transData)
LM=limbs();LM=LM[LM.id.isin(H.id)];LW={(i,int(p)):b for i,p,b in zip(LM.id,LM.pos,LM.b)}
for a,t in ORD:
    ax.text(W/2,y-.4,t,ha='center',va='top',fontsize=9);y-=gap
    for g,x0 in ((A[a],0),(B[a],W-cw*C)):
        for j,(_,r) in enumerate(g.iterrows()): c=j%C;one(r,x0+((c if x0 else C-1-c)+.5)*cw,y-(j//C+.5)*ch)
    y-=L[a]*ch
fig.savefig('deep/people/figs/sixth.pdf');fig.savefig('deep/people/figs/sixth.png',dpi=150)
