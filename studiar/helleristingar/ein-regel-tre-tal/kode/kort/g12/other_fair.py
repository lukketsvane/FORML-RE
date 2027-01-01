"""Two other fair rules beside the count. One lets a new limb start on limbs alone, never on the body between them; the other holds all forms equally likely. What each would give for the 508 clear painted figures with six limbs, and its largest miss over the eight numbers of the 892 with six to eight."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from weight import *
from trees import moves
LIMB={4:np.ones(1)}
for k in range(4,12):
    q=np.zeros(len(CODE[k+1]))
    for p,c in zip(LIMB[k],CODE[k]): t=[IX[k+1][t] for a,tips,t in moves(c) if a=='edge' and tips>=1];assert len(t)==k;np.add.at(q,t,p/k)
    LIMB[k+1]=q
FORM={k:np.ones(len(CODE[k]))/len(CODE[k]) for k in K}
Q=pd.read_pickle('v11/Q.pkl');Z=Q[Q.technique=='painting'];V=vec(Z);six=V[SL[6]];r=PAIR[6]==2
print('painted, six limbs',int(six.sum()),'rows',int(six[r].sum()),'three forks',int(six[~r].sum()))
for n,L in (('the count',LAW),('on limbs alone',LIMB),('all forms alike',FORM)):
    e=[(V[SL[k]],V[SL[k]].sum()*np.asarray(L[k])) for k in (6,7,8)];miss=max(abs(int(round(i))-int(round(j))) for a,b in e for i,j in zip(a,b))
    print(f'{n:16s} three forks {six.sum()*np.asarray(L[6])[~r].sum():.1f} | largest miss {miss} |',' | '.join(' '.join(f'{int(i)}/{j:.0f}' for i,j in zip(a,b)) for a,b in e))
