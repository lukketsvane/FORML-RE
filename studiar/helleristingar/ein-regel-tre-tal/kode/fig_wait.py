"""How long do you wait for three pairs? Six limbs can be joined in two ways, and the count gives one figure in seven three pairs. A row for each kind, as long as the wait: grey, limbs on one line; black, three pairs. Every figure has six limbs and only clear joints."""
import sys,json;sys.path.insert(0,'work')
from draw import *
from base import pd,usable
import cut as CUT
from weight import CODE,PAIR,IX
from fig_ruler import shape,chair
from fig_globe import beast
R=json.load(open('work/weight.json'));p6=lambda q:[int(PAIR[6][IX[6][c]]) for c in q.cub_t33];six=lambda q:q[(q.k_t33==6)&(q['c1.0']==q.cub_t33)].copy();GREY='#9c9c9c';PER,PX,X0,RH=20,5.4,33.,7.2
D=pd.read_parquet('work/D.parquet');U=six(D[usable(D)&~D.dup]);U['p']=p6(U);S=pd.read_csv('work/names/final.csv');U['named']=U.id.isin(set(S[S.stands].id));ID=D.set_index('i').id
M=pd.read_parquet('work/o_organisms_open.parquet');M=six(M[M.share>=.8]);M['p']=p6(M);C=six(pd.read_parquet('work/o_chairs_open.parquet'));C['p']=p6(C)
JOB=[('ships','Ships',U[(U.mclass=='bronze_age_ship')&U.named],4951),('goats','Goats',U[(U.mclass=='caprid')&U.named],45142),('four-legged','Four-legged animals',U[(U.mclass=='quadruped_other')&U.named],74125),('painted','Painted figures',U[U.technique=='painting'],48105),('count','The count',None,None),('people','People',U[(U.mclass=='anthropomorph')&(U.technique!='painting')],81641),('other animals','Other real animals',M[~M.set.str.contains('mammal|plant')],None),('mammals','Real mammals',M[M.set.str.contains('mammal')],None),('chairs','Chairs',C,None)]
rows=[(k,n,q,l,*((R[k]['six'],R[k]['three']) if k!='count' else (105,15))) for k,n,q,l in JOB];rows=[(*r,int(round(r[4]/r[5]))) for r in rows]
H=sum(RH*-(-r[6]//PER)+2. for r in rows)+1;fig=page(141,H);ax=canvas(fig);y=H-.5;rng=np.random.default_rng(11)
for key,name,q,last,n,t,w in rows:
    L=-(-w//PER);ax.text(0,y-RH/2+1.6,name,fontsize=8.8,va='center',fontweight='bold' if key=='count' else 'normal');ax.text(0,y-RH/2-1.9,f'one in {w}',fontsize=8.8,va='center',style='italic')
    if q is not None:
        a,b=q[q.p==2],q[q.p==3];sd=lambda:int(rng.integers(1e6))
        if last: a=a.sort_values(['share','rough'],ascending=[False,True]).drop_duplicates('site').head(max(40,int(1.6*w)));ids=list(a.id.sample(w-1,random_state=sd()))+[ID[last]];assert last in set(q[q.p==3].i),key
        elif key!='chairs': ids=list(a.sample(w-1,random_state=sd()).key)+[b.sample(1,random_state=sd()).key.iloc[0]]
        else: sd();ids=['O144065','OK-08608B'];assert ids[0] in set(a.id) and ids[1] in set(b.id)
    for i in range(w):
        x,yy=X0+PX*(i%PER+.5),y-RH*(i//PER+.5);new=i==w-1;col=INK if new else GREY;s=5.6 if new else 5.15
        if key=='count': CUT.cut(ax,CODE[6][int(np.argmax(PAIR[6]==(3 if new else 2)))],x,yy,s,s=i+3,color=col,spread=1.2,w=(.055,.065),bend=.4)
        elif last: figure(ax,ids[i],x,yy,s,color=col)
        elif key!='chairs': beast(ax,ids[i],x,yy,s,col)
        else: shape(ax,chair(ids[i]),x,yy,s,col)
    y-=RH*L+2.
fig.savefig('work/figs/wait.pdf');fig.savefig('work/figs/wait.png',dpi=170);print([(r[0],r[4],r[5],r[6]) for r in rows],'height',round(H,1))
