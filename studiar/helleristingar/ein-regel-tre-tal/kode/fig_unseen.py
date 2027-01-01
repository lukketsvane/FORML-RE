"""What the count does not see: a wheel, a spiral, a snake, a sole, a face and a patterned turtle, all from rock."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *
A=[int(a) for a in sys.argv[1:]] or [66094,88108,39054,26567,53641,91490];D=pd.read_parquet('work/D.parquet').set_index('i');W,H=141,21;fig=page(W,H);ax=canvas(fig)
for n,i in enumerate(A): figure(ax,D.id[i],8.6+24.76*n,H/2,17.2);print(i,D.catalogue[i],D.country[i],D.site[i],'limbs',D.k_t33[i],'holes',D.holes[i])
fig.savefig('work/figs/unseen.pdf');fig.savefig('work/figs/unseen.png',dpi=150)
