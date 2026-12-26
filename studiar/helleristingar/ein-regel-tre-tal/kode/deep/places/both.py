"""the edge of the rock with both halves together: the numbers in the text"""
import sys;sys.path[:0]=['work','deep/places']
from lean import *
from hand2 import auc,dist
from edge import KIND
also_atlas();D=[figs(h)[0] for h in (0,1)];rng=np.random.default_rng(3);T=pd.concat([edges(d,lean(d)) for d in D],ignore_index=True);T['kind']=T.cell.str.split(' | ',regex=False).str[2]
print('within each half, then laid together: %.1f [%.1f %.1f] n %d rocks %d'%sums(T,rng),' ; '.join('%s %.1f [%.1f %.1f] n %d r %d'%(KIND[k],*sums(q,rng)) for k,q in T.groupby('kind')))
g=T.groupby('cell');c=pd.DataFrame({'s':100*g.s.mean(),'n':g.size(),'r':g.rock.nunique()});c=c[(c.n>=20)&(c.r>=5)];print('places and kinds',len(c),'above 50:',(c.s>50).sum(),'median',c.s.median().round(1))
d=pd.concat(D,ignore_index=True);F=lean(d)
q=d[(d.source=='archive:shfa')&(d.mclass=='bronze_age_ship')];x=F.loc[q.index].reset_index(drop=True);q=q.reset_index(drop=True);R=pd.factorize(q.rock)[0];S=R[:,None]==R;np.fill_diagonal(S,False);O=R[:,None]!=R;p=pd.factorize(q.place)[0];P=p[:,None]==p
o=auc(dist(x),{'one':S,'two':O&P},O&~P,R,rng);print('ships',len(q),{k:np.round(v[:3],1).tolist() for k,v in o.items()})
b=d[(d.book=='pager')&(d.mclass=='anthropomorph')];x=F.loc[b.index].reset_index(drop=True);b=b.reset_index(drop=True);R=pd.factorize(b.rock)[0];S=R[:,None]==R;np.fill_diagonal(S,False);O=R[:,None]!=R;p=pd.factorize(b.place)[0];P=p[:,None]==p
o=auc(dist(x),{'one':S,'two':O&P},O&~P,R,rng);print('Brandberg people',len(b),{k:np.round(v[:3],1).tolist() for k,v in o.items()})
