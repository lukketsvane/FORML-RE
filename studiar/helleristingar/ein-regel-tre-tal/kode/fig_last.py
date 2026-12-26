"""The one form with twelve limbs or fewer that no figure in the database has, in the rough hand. Drawn large for the last page."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *
import cut
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];O=tab(E);miss=[(k,forms(k,True)[i]) for k in O for i in np.where(O[k]==0)[0]];print(miss);k,f=miss[0];assert len(miss)==1 and k==12
if 'look' in sys.argv:
    W,H=200,130;fig=page(W,H);ax=canvas(fig)
    for n in range(24): cut.cut(ax,f,12.5+25*(n%8),H-22-43*(n//8),23,s=n,spread=1.3,w=(.03,.036),bend=.28,rough=1.2,lim=(.75,1.35));ax.text(2+25*(n%8),H-6-43*(n//8),str(n),fontsize=7)
    fig.savefig('work/figs/_last.png',dpi=130)
else: fig=page(110,110);ax=canvas(fig);cut.cut(ax,f,55,55,104,s=int(sys.argv[1]) if len(sys.argv)>1 else 0,spread=1.3,w=(.03,.036),bend=.28,rough=1.2,lim=(.75,1.35));fig.savefig('work/figs/last.pdf');fig.savefig('work/figs/last.png',dpi=130)
