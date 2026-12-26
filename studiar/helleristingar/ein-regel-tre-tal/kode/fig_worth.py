"""What a likeness is worth. Eight pairs, each of two clear figures from two continents with the same form: above, rows with six, eight, ten and twelve limbs; below, forms that branch. Under each pair so many coins as the tosses that must all fall heads to be as rare as a stranger with that form (clear figures from rock with as many limbs)."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *;from fig_clear import crowded
from matplotlib.patches import Circle
NAME=dict(AM='Armenia',US='United States',AU='Australia',NA='Namibia',PK='Pakistan',SE='Sweden',EG='Egypt',RU='Russia',NO='Norway',IT='Italy',MX='Mexico',IN='India')
PAIRS=[[(33149,92586),(90468,92028),(43530,94703),(2607,24971)],[(67892,91157),(5036,92056),(77406,59062),(4155,98416)]]
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');U=D[usable(D)&~D.dup];C=U[U.k_t33.between(6,12)&(U['c1.0']==U.cub_t33)]
    if len(sys.argv)>1: a=[int(x) for x in sys.argv[1:]];PAIRS=[[tuple(a[8*r+2*c:8*r+2*c+2]) for c in range(4)] for r in range(2)]
    W,H=141,71;fig=page(W,H);ax=canvas(fig);cw=W/4;s=14.6
    for c,n in enumerate(('six limbs','eight limbs','ten limbs','twelve limbs')): ax.text(cw*(c+.5),H-.4,n,fontsize=9.8,style='italic',ha='center',va='top')
    for r,row in enumerate(PAIRS):
        for c,(a,b) in enumerate(row):
            A,B=D.loc[a],D.loc[b];assert A.cub_t33==B.cub_t33==A['c1.0']==B['c1.0'] and A.k_t33==6+2*c and A.continent!=B.continent,(a,b,A.cub_t33,B.cub_t33);q=C[C.k_t33==A.k_t33];p=(q.cub_t33==A.cub_t33).mean();w=-np.log2(p);n=int(round(w));x=cw*(c+.5);y=H-14.4-34*r
            for i,d,dx in ((a,A,-8.4),(b,B,8.4)):
                figure(ax,d.id,x+dx,y,s,color='#d6d6d6')
                for l in crowded(d.id)[0]: l=l*s+[x+dx,y];ax.plot(l[:,0],l[:,1],color=INK if r else '#8a8a8a',lw=1.5,solid_capstyle='round',solid_joinstyle='round',zorder=4)
                ax.text(x+dx,y-10.4,NAME[d.country],fontsize=8.6,ha='center',va='center',color='#6b6b6b')
            for j in range(n):
                X=x+(j-(n-1)/2)*4.4;ax.add_patch(Circle((X,y-15.2),1.75,facecolor=INK,edgecolor='none',zorder=5));ax.add_patch(Circle((X,y-15.2),1.28,facecolor='none',edgecolor='white',lw=.5,zorder=6))
            if not n: ax.text(x,y-15.2,'nothing',fontsize=9.2,ha='center',va='center')
            print(A.k_t33,'row' if not r else 'branched',a,A.country,b,B.country,f'share {p:.3f} tosses {w:.2f} coins {n}; {(q.cub_t33==A.cub_t33).sum()} of {len(q)}')
    fig.savefig('work/figs/worth.pdf');fig.savefig('work/figs/worth.png',dpi=170)
