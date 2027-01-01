"""Every goat whose horn can be read, sorted by the way it looks; in each place the two flocks meet at a line"""
from mean import *
also_atlas();t=goats();t=t[~t.id.isin(['manp3-t066-13','manp3-t066-07','geghama-martirosyan1981-w6-p212-01','geghama-martirosyan1981-w6-p141-26'])];   # a flower, a ladder and two snakes
print(len(t));W=141;c=4.75;rh=4.5;C=28.;H=sum(np.ceil((t.reg==r).sum()/C)*rh+7.2 for r in ORDER)+.6;fig=page(W,H);ax=canvas(fig);y=H-.3
ID={}
for r in ORDER:
    q=t[t.reg==r].sample(frac=1,random_state=4);n=len(q);m=int(np.ceil(n/C));R_=q.id[q.side>0].tolist();L_=q.id[q.side<0].tolist();cr=int(np.ceil(len(R_)/m));cl=int(np.ceil(len(L_)/m));b=W*len(R_)/n;w=min((b-1.)/cr,(W-b-1.)/cl)
    ax.text(0,y-3,NAME[r],fontsize=10.5,va='center');ax.text(b,y-3,f'{len(R_)}   {len(L_)}',fontsize=10.5,va='center',ha='center',style='italic');y-=6
    def put(f,x,yy,s):
        P=[p*[s,1] for p in inframe(f)];X=np.vstack(P);lo,hi=X.min(0),X.max(0);k=min(w*.9,rh*.92)/max(hi-lo);ax.add_patch(PathPatch(compound([(p-(lo+hi)/2)*k+[x,yy] for p in P]),facecolor=INK,edgecolor='none',lw=0,zorder=3))
    for lst,s in ((R_,1),(L_,-1)):
        base,ex=divmod(len(lst),m);k=0
        for i in range(m):
            for j in range(base+(i<ex)): ID[(r,s,i,j)]=lst[k];put(lst[k],b-s*(.8+w*(j+.5)),y-rh*(i+.5),s);k+=1
    ax.plot([b,b],[y,y-m*rh],color=MID,lw=.5);y-=m*rh+1.2
ax.set_xlim(0,W);ax.set_ylim(0,H);print(H);fig.savefig('deep/goats/figs/meet.pdf');fig.savefig('deep/goats/figs/meet.png',dpi=150)

import json
if len(sys.argv)>1:
    g=page(200,60);a=canvas(g);n=0
    for key in [('Geghama',1,2,j) for j in (9,10)]+[('Syunik',1,5,j) for j in (9,10,11)]+[('Indus',1,5,j) for j in (5,6,7)]+[('Indus',-1,7,j) for j in (0,1,2)]:
        figure(a,ID[key],8+16*n,30,14);a.text(8+16*n,12+4*(n%3),ID[key],fontsize=5,ha='center');n+=1
    g.savefig('deep/goats/odd.png',dpi=140)
