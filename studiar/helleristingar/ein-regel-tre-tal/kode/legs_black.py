import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/goats')
from mean import *
from tone import *
from geom import raster,polys
also_atlas();t=pd.read_pickle('deep/goats/both.pkl');L=lines();t=t[t.n_legs.isin([4])&~t.id.isin(AVOID)&t.leg.between(np.log(.28),np.log(.40))&(t.leg_var<.30)&(t.ly<.16)&(t.leg_last>.6)&(t.rough<1.4)];t['hn']=np.exp(t.horn);print(len(t),t.reg.value_counts().to_dict())
def norm(P): X=np.vstack(P);lo,hi=X.min(0),X.max(0);return (lo+hi)/2,(hi-lo).max()
def goat(ax,f,x,y,S,light=GREY):
    P=inframe(f);c,w=norm(P);F=Fig(raster([np.asarray(p,float)*[1,-1] for p in P],900));Y,leg,h,b,r=frame(L[f]);I=[F.edge((Y[j][-1]-c)/w) for j in leg];q=[(p-c)/w for p in P];F.draw(ax,x+c[0]*S,y+c[1]*S,w*S,I,own=q,light=light);return np.vstack(P).min(0)*S,np.vstack(P).max(0)*S,[Y[j][-1] for j in leg]
if __name__=='__main__':
    B=[.4,.55,.7,.85,1.0,1.15,1.35,1.7,2.4];fig=page(260,8*30);ax=canvas(fig);S=11;y=8*30
    for i in range(8):
        q=t[t.hn.between(B[i],B[i+1])].sort_values('leg_var').head(40).pipe(lambda z:z.sample(min(9,len(z)),random_state=3+i));x=4;y-=30
        for f in q.id:
            try: lo,hi,_=goat(ax,f,x+9,y+8,S)
            except Exception as e: print(f,repr(e)[:80]);continue
            ax.text(x+4,y+1,f'{f[-20:]} {np.exp(q.set_index("id").horn[f]):.2f} {q.set_index("id").reg[f][:2]}',fontsize=4.6);x+=28
    fig.savefig('tmp/look/held_goats.png',dpi=110)
