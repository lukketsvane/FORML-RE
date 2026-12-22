"""Candidate carvings for every form: clean outline, long clear limbs, the same form at three limb thresholds."""
import sys,pickle;sys.path.insert(0,'work')
from base import *;from draw import *
def table(halves=(0,1)):
    D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup&D.half.isin(halves)].copy();L=pd.read_parquet('work/L.parquet');U['p']=U.i.map(L.groupby('i').p.median());U['pmin']=U.i.map(L.groupby('i').p.min());U['slim']=U.i.map(L.assign(r=L.p/L.b).groupby('i').r.min())
    c=(U.share>=.97)&(U.flat<.09)&(U.rough<1.12)&(U.nseg>60)&(U.step<.02)&(U.split_t33==0);U=U[c].copy();U['stable']=(U.cub_t20==U.cub_t33).astype(int)+(U.cub_t50==U.cub_t33);U['score']=U.stable*1.+U.pmin.clip(upper=.15)*8+U.slim.clip(upper=4)*.35-(U.holes>1)*.6-(U.rough-1)*6;return U
def sheet(U,F,out,n=12,size=15,dpi=88,label=True):
    W=20+n*(size+2);H=len(F)*(size+2)+4;fig=page(W,H);ax=canvas(fig)
    for r,(k,c) in enumerate(F):
        y=H-3-(r+.5)*(size+2);icon(ax,c,9,y,13,.9);q=U[(U.k_t33==k)&(U.cub_t33==c)].sort_values('score',ascending=False).drop_duplicates('sitekey' if 'sitekey' in U else 'site').head(n)
        for j,(i,x) in enumerate(q.iterrows()): figure(ax,x.id,20+(j+.5)*(size+2),y,size);ax.text(20+j*(size+2),y+size/2,f'{x.i}',fontsize=4.5,va='top')
    fig.savefig(out,dpi=dpi);plt.close(fig)
if __name__=='__main__':
    h=(0,) if len(sys.argv)>1 else (0,1);U=table(h);print(len(U));F=[(k,c) for k in range(4,13) for c in forms(k,True)];print(len(F))
    for j,(a,b) in enumerate(((0,9),(9,18),(18,27),(27,36),(36,45),(45,54),(54,63),(63,73),(73,82))): sheet(U,F[a:b],f'work/pick{j}.png')
