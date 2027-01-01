import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
from tone import *
from geom import raster,polys
also_atlas();t=pd.read_pickle('deep/people/both.pkl');t=t[t.near&~t.na&~t.id.isin(AVOID)&((t.bL-t.bR).abs()<9)&(t.rough<1.3)&(t.holes<=1)&t.k.between(5,7)&((t.lenL/t.lenR).between(.8,1.25))];t['m']=(t.bL+t.bR)/2;print(len(t))
def man(ax,r,x,y,S,light=GREY):
    P=outline(r.id);X=np.vstack(P);lo,hi=X.min(0),X.max(0);c,w=(lo+hi)/2,(hi-lo).max();F=Fig(photo(r.id));I=[];q=[(p-c)/w for p in P]
    for j in (r.armL,r.armR):
        l=r.lines[int(j)];E_=[(np.array([z[0]-256/496,-(z[1]-256/496)])-c)/w for z in (l[0],l[-1])];tip=min(E_,key=lambda e:min(np.hypot(*(v-e)) for v in F.tips.values()));I.append(F.edge(tip))
    F.draw(ax,x,y,S,I,own=q,light=light);return (hi-lo)/w*S
if __name__=='__main__':
    B=[0,25,45,62,78,92,105,120,140,180];fig=page(270,9*27);ax=canvas(fig);y=9*27
    for i in range(9):
        q=t[t.m.between(B[i],B[i+1])];q=q.sample(min(12,len(q)),random_state=5+i);y-=27
        for n,r in enumerate(q.itertuples()):
            try: man(ax,r,11+22*n,y+15,19)
            except Exception as e: print(r.id,repr(e)[:80]);continue
            ax.text(2+22*n,y+2,f'{r.id[-19:]} {r.m:.0f}',fontsize=4.4)
    fig.savefig('tmp/look/held_people.png',dpi=110)
