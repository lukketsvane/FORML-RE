"""Contact sheets for two readers who do not know the catalogue's names: every clear figure with six to twelve limbs that is called a person, a goat, another four-legged animal or a ship, and every six-limbed figure called a person. Shuffled, 80 to a sheet, numbered by place only."""
import sys;sys.path.insert(0,'work')
from base import *
from draw import *
from joblib import Parallel,delayed
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)];C=A[A['c1.0']==A.cub_t33]
q=pd.concat([C[C.mclass.isin(['anthropomorph','quadruped_other','caprid'])|(C.family=='vessel')],A[(A.mclass=='anthropomorph')&(A.k_t33==6)]]);q=q[~q.index.duplicated()].sample(frac=1,random_state=2026)
q[['id','mclass','country','source','k_t33']].reset_index(drop=True).to_csv('work/names/order.csv');ids=q.id.tolist();N=80;S=[ids[i:i+N] for i in range(0,len(ids),N)]
def sheet(s):
    W,H=280,236;fig=page(W,H);ax=canvas(fig)
    for j,i in enumerate(S[s]):
        c,r=j%10,j//10;X=14+28*c;Y=H-13-29.4*r
        try: figure(ax,i,X,Y,23)
        except Exception as e: ax.text(X,Y,'?',ha='center')
        ax.text(X-12.6,Y+11.2,str(j+1),fontsize=6,color='#666666',va='top')
    for c in range(1,10): ax.plot([28*c]*2,[0,H],color='#dddddd',lw=.3)
    for r in range(1,8): ax.plot([0,W],[H+1.3-29.4*r]*2,color='#dddddd',lw=.3)
    fig.savefig(f'work/names/s{s:02d}.png',dpi=130);plt.close(fig)
if __name__=='__main__': print(len(ids),'figures',len(S),'sheets',q.mclass.value_counts().to_dict());Parallel(4)(delayed(sheet)(s) for s in range(len(S)))
