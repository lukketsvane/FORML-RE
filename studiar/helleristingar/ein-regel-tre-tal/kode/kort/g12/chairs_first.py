"""The chairs of page 17 with six limbs, in the order of the year that their museum gives. Black: the limbs that sit in forks."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from fig_alive import *
from fig_ruler import chair
from final import raster,SIZE
import pandas as pd
Y=pd.read_pickle('g12/chairs_year.pkl');q=Y[(Y.k_t33==6)&(Y['c1.0']==Y.cub_t33)&Y.year.notna()].copy();q['year']=q.year.astype(int);q=q.sort_values(['year','id']).reset_index(drop=True)
seat=lambda i:raster([np.asarray(p,float)*[1,-1] for p in chair(i)],SIZE)
n=4;W=141.;cw=W/n;rh=29.5;SEP=9.;old=q[q.year<1925];new=q[q.year>=1925];R=lambda z:-(-len(z)//n);H=(R(old)+R(new))*rh+SEP+6
if __name__=='__main__':
    print(len(old),len(new),(old.pairs>2).sum(),(new.pairs>2).sum());fig=page(W,H);ax=canvas(fig);y=H-3
    for z in (old,new):
        for i,r in enumerate(z.itertuples()):
            x=(i%n+.46)*cw;yy=y-(i//n)*rh-13.;t=show(ax,seat(r.id),x,yy,24.,r.cub_t33);ax.text((i%n+1)*cw-.4,yy-11.2,str(r.year),fontsize=9.5,ha='right',va='center')
        y-=R(z)*rh+SEP
    ax.plot([0,W],[H-3-R(old)*rh-SEP/2+1.2]*2,color=INK,lw=.7);[p.set_facecolor('#c4c4c4') for p in ax.patches];fig.savefig('g12/new/chairs_first.pdf');fig.savefig('g12/look/chairs_first.png',dpi=130);print(H)
