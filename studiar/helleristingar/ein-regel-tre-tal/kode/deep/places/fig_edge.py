"""Every place and kind of both halves, one real figure for each, in columns two points wide: how often a figure from its own rock is more like it than one from another rock of the same place, in what neither pen nor sheet can change. Left of the line grey, right of it black. Figure: edge.pdf"""
import sys;sys.path[:0]=['work','deep/places']
from lean import *
from ink import ink
also_atlas();DD=[figs(h)[0] for h in (0,1)];t=pd.concat([edges(d,lean(d)) for d in DD],ignore_index=True);d=pd.concat(DD,ignore_index=True);g=t.groupby('cell');c=pd.DataFrame({'s':100*g.s.mean(),'n':g.size(),'r':g.rock.nunique()});c=c[(c.n>=20)&(c.r>=5)].sort_values('s');print(len(c),'above 50:',(c.s>50).sum(),'median',c.s.median().round(1))
BAD=set(x.split()[0] for x in open('deep/places/drop_edge.txt')) if os.path.exists('deep/places/drop_edge.txt') else set()
c['col']=np.floor(c.s/2).astype(int);lo,hi=c.col.min(),c.col.max();CW=min(141/(hi-lo+1),11);RH=6.35;mx=c.groupby('col').size().max();B=9;fig=page(141,B+RH*mx+1);ax=canvas(fig);X=lambda v:(v/2-lo)*CW
from ink import smooth
for col,q in c.groupby('col'):
    for j,(cell,r) in enumerate(q.sort_values('s').iterrows()):
        m=d[(d.cell==cell)&~d.id.isin(BAD|AVOID)];v=m[m.clear&m.solid&(m.k>=5)];v=v if len(v) else m[m.k>=5];f=v.sample(1,random_state=3).id.iloc[0];o=np.vstack(smooth(f));w,h=np.ptp(o,0);z=min((CW-1)/w,(RH-1)/h);ink(ax,f,(col-lo+.5)*CW,B+RH*(j+.5),z,color=INK if r.s>50 else '#a3a3a3');print(round(r.s,1),f,cell)
ax.plot([0,(hi-lo+1)*CW],[B-1]*2,color=MID,lw=.4);ax.plot([X(50)]*2,[B-2.4,B+RH*mx+1],color=INK,lw=.5)
for v in range(50,2*hi+1,10): ax.plot([X(v)]*2,[B-1,B-2.4],color=MID,lw=.4);ax.text(X(v),B-5.2,f'{v} of 100' if v==50 else str(v),fontsize=9.5,ha='center',va='center')
fig.savefig('deep/places/figs/edge.pdf');fig.savefig('deep/places/figs/edge.png',dpi=150)
