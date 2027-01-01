"""The 73 hunters and warriors that were left out of the check of names by mistake: two sheets of 80 as in names_sheets.py, mixed with 87 figures that were read before (goats, other animals, ships), no names, new order."""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['work','v11']
from base import *
from draw import *
Q=pd.read_pickle('v11/Q.pkl');L=pd.read_csv('pub/lesingar.csv');P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])&~Q.id.isin(L.id)];assert len(P)==73
R=L[L.stands&(L.k_t33.between(6,12))&L.id.isin(Q.id)];O=pd.concat([R[R.mclass=='caprid'].sample(30,random_state=1),R[R.mclass=='quadruped_other'].sample(27,random_state=1),R[R.mclass=='bronze_age_ship'].sample(30,random_state=1)])
q=pd.concat([P[['id','mclass']].assign(new=True),O[['id','mclass']].assign(new=False)]).sample(frac=1,random_state=2027).reset_index(drop=True);q.to_csv('g12/names73/order.csv');ids=q.id.tolist()
for s in range(2):
    W,H=280,236;fig=page(W,H);ax=canvas(fig)
    for j,i in enumerate(ids[80*s:80*s+80]):
        c,r=j%10,j//10;X=14+28*c;Y=H-13-29.4*r;figure(ax,i,X,Y,23);ax.text(X-12.6,Y+11.2,str(j+1),fontsize=6,color='#666666',va='top')
    for c in range(1,10): ax.plot([28*c]*2,[0,H],color='#dddddd',lw=.3)
    for r in range(1,8): ax.plot([0,W],[H+1.3-29.4*r]*2,color='#dddddd',lw=.3)
    fig.savefig(f'g12/names73/s{s:02d}.png',dpi=130);plt.close(fig)
print(len(q),q.new.sum())
