"""End page: the one form with twelve limbs that no carving in the database has."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];O=tab(E);miss=[(k,forms(k,True)[i]) for k in O for i in np.where(O[k]==0)[0]];print(miss)
k,f=miss[0];assert len(miss)==1 and k==12
fig=page(70,70);ax=canvas(fig);icon(ax,f,35,35,62,1.6);fig.savefig('work/figs/end.pdf');fig.savefig('work/figs/end.png',dpi=130)
