"""A third reader for every figure on which the first two did not agree. New sheets, new order, no names."""
import sys;sys.path.insert(0,'work')
import names_sheets as ns
from names_sheets import *
Q=pd.read_csv('work/names/read.csv',index_col=0,keep_default_na=False);T=Q[Q.A!=Q.B].sample(frac=1,random_state=7);T.to_csv('work/names/third_order.csv');ids=T.id.tolist()
def sheet3(s):
    W,H=280,236;fig=page(W,H);ax=canvas(fig)
    for j,i in enumerate(ids[80*s:80*s+80]): c,r=j%10,j//10;X=14+28*c;Y=H-13-29.4*r;figure(ax,i,X,Y,23);ax.text(X-12.6,Y+11.2,str(j+1),fontsize=6,color='#666666',va='top')
    for c in range(1,10): ax.plot([28*c]*2,[0,H],color='#dddddd',lw=.3)
    for r in range(1,8): ax.plot([0,W],[H+1.3-29.4*r]*2,color='#dddddd',lw=.3)
    fig.savefig(f'work/names/t{s:02d}.png',dpi=130);plt.close(fig)
n=(len(ids)+79)//80;print(len(ids),'figures',n,'sheets, last has',len(ids)-80*(n-1));Parallel(4)(delayed(sheet3)(s) for s in range(n))
