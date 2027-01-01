"""test.py 0|1. Three predictions on the edge of the rock, thresholds fixed on half 0. Take a figure, one from its own rock and one from another rock of the same place in the same book, all of one kind. What is compared is only what neither pen nor sheet can change: number of limbs, slenderness, length and unevenness of the limbs (lean.py)."""
import sys;h=int(sys.argv[1]);sys.path[:0]=['work','deep/places']
from lean import *
from hand2 import auc,dist
also_atlas();d,_=figs(h);F=lean(d);rng=np.random.default_rng(3);say=lambda n,ok:print(n,'held' if ok else 'fell')
t=edges(d,F);a=sums(t,rng);say(f'1. the one from its own rock is the more alike in at least 52.5 cases of 100: {a[0]:.1f} [{a[1]:.1f} {a[2]:.1f}], {a[3]} figures on {a[4]} rocks.',a[0]>=52.5)
g=t.groupby('cell');c=pd.DataFrame({'s':g.s.mean(),'n':g.size(),'r':g.rock.nunique()});c=c[(c.n>=20)&(c.r>=5)];say(f'2. so it is in at least 8 of 10 places and kinds (20 figures, 5 rocks or more): {(c.s>.5).sum()} of {len(c)}.',(c.s>.5).mean()>=.8)
q=d[(d.source=='archive:shfa')&(d.mclass=='bronze_age_ship')];x=F.loc[q.index].reset_index(drop=True);q=q.reset_index(drop=True);R=pd.factorize(q.rock)[0];S=R[:,None]==R;np.fill_diagonal(S,False);O=R[:,None]!=R;p=pd.factorize(q.place)[0];P=p[:,None]==p
o=auc(dist(x),{'one':S,'two':O&P},O&~P,R,rng);u,v=o['one'],o['two'];say(f'3. ships of the largest archive, against ships from other places: on one rock at least 55, on two rocks of one parish at most 52: {u[0]:.1f} [{u[1]:.1f} {u[2]:.1f}] and {v[0]:.1f} [{v[1]:.1f} {v[2]:.1f}], {len(q)} ships.',u[0]>=55 and v[0]<=52)
