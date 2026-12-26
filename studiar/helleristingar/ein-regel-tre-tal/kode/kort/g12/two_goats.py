"""Two goats with seven limbs from one place, Thalpan on the upper Indus: one all strokes, one a body with limbs. Beside each its form."""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']+sys.argv[1:]
from draw import *
from draw import soft,outline
import pandas as pd
Q=pd.read_pickle('v11/Q.pkl').set_index('id');W,H=141.,33.
def draw(P,name):
    fig=page(W,H);ax=canvas(fig)
    for f,x,big,sx in P:
        X=np.vstack(outline(f));lo,hi=X.min(0),X.max(0);s=big/(hi-lo)[1];c=(lo+hi)/2*s;soft(ax,f,x-c[0],H/2-c[1],s,INK);print(f,Q.loc[f].cub_t33,Q.loc[f].pairs,((hi-lo)*s).round(1));icon(ax,Q.loc[f].cub_t33,x+sx,H/2,15.,lw=1.4,kind=spine)
    fig.savefig(f'g12/new/{name}.pdf');fig.savefig(f'g12/new/{name}.png',dpi=130);print(os.path.getsize(f'g12/new/{name}.pdf')//1000,'kB')
if __name__=='__main__':
    if len(sys.argv)>1:
        for j,f in enumerate(sys.argv[1:]): draw([('manp8-t016-01',21.,32.,36.),(f,95.,38.,34.)],f'try_goats{j}')
    else: draw([('manp8-t016-01',20.,26.,32.),('manp9-t060-11',93.,32.,32.)],'two_goats')
