"""The thesis in one line of figures. Five people with six limbs, the sixth black, and the ship from Skindelsröd, where the plan has work for every limb."""
import sys;sys.path[:0]=['v11','work'];ARG=sys.argv[1:];sys.argv=sys.argv[:1]
from sixth import *
from long import full
also_atlas();S6['j']=-1;X=pd.DataFrame([(r.id,*extra(r)) for r in S6.itertuples()],columns=['id','j','miss']);Z=S6.drop(columns='j').merge(X,on='id')
L={a:Z[Z.on==a].sort_values('e0at').reset_index(drop=True) for a in ('head','arm','trunk','leg')}
if 'list' in ARG:
    for a,q in L.items(): print(a,len(q),[(i,x) for i,x in enumerate(q.id)][:80])
    sys.exit()
PICK=[('arm',16),('trunk',46),('arm',38),('trunk',9),('trunk',66)]
W0,H0=141.,34.;fig=page(W0,H0);ax=canvas(fig);cw=15.6
for i,(a,n) in enumerate(PICK): r=L[a].iloc[n];print(a,n,r.id);put(ax,r.id,(r.j,),(i+.5)*cw,H0/2,cw*.92,H0*.96)
P=full('shfa-122461-c207',.0004,.00002);X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=(W0-5*cw-5)/(hi-lo)[0];ax.add_patch(PathPatch(solid([(p-lo)*s+[5*cw+5,H0/2-(hi-lo)[1]*s/2] for p in P]),facecolor='#bdbdbd',edgecolor='none'))
save(fig,'plan',150)
