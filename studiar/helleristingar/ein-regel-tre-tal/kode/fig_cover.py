"""Cover: four figures from four continents with one form, seven limbs on one line."""
import sys;sys.path.insert(0,'work')
from base import *;from axis import *;from draw import soft,outline,compound,PathPatch,INK
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');I=[(63776,46,104,66),(90311,118,104,56),(74450,43,36,60),(91833,120,37,56)];one=D.cub_t33[63776];W,H=165,139;fig=page(W,H);ax=canvas(fig)
    for i,x,y,s in I: r=D.loc[i];assert r.k_t33==7 and r.cub_t33==one==r['c1.0']==r['c1.5'];soft(ax,r.id,x,y,s);[ax.add_patch(PathPatch(compound([q*s+[x,y]]),facecolor=INK,edgecolor=INK,lw=.6,zorder=3)) for q in outline(r.id) if i==90311];axis(ax,r.id,x,y,s,color='white',lw=1.5);print(i,r.country,r.site,r.technique,r.continent)
    fig.savefig('work/figs/cover.pdf');fig.savefig('work/figs/cover.png',dpi=110)
