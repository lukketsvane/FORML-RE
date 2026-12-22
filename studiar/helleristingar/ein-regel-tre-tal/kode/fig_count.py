"""Counted against found: the open half, the sealed half, only figures with no joint in doubt, and real mammals."""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *;from trees import parse
def forks(c):
    A=parse(c);return sum(sum(len(A[w])==1 for w in A[u])==2 for u in A if len(A[u])>1)
LO,HI=2e-4,1.6
def panel(fig,x0,y0,w,E,title,note,left,low):
    W,H=fig.get_size_inches()/MM;ax=fig.add_axes([x0/W,y0/H,w/W,w/H]);ax.set_xscale('log');ax.set_yscale('log');ax.plot([LO,HI],[LO,HI],color=INK,lw=.5,zorder=1);O=tab(E)
    for k in range(6,13):
        o=O[k];n=o.sum();F=forms(k,True)
        if n<30: continue
        for j in np.nonzero(o)[0]: one=forks(F[j])==2;ax.plot(LAW[k][j],o[j]/n,'o',ms=3.7 if one else 3.1,mfc='white' if one else INK,mec=INK if one else 'white',mew=.8 if one else .35,zorder=4 if one else 3)
    ax.set_xlim(LO,HI);ax.set_ylim(LO,HI);T=[1e-3,1e-2,1e-1,1];L=['0.1','1','10','100'];ax.set_xticks(T,L if low else ['']*4);ax.set_yticks(T,L if left else ['']*4);ax.minorticks_off();ax.tick_params(length=2.2,width=.5,labelsize=9)
    for s in ('top','right'): ax.spines[s].set_visible(False)
    if low: ax.set_xlabel('counted, %',fontsize=9.5,labelpad=2)
    if left: ax.set_ylabel('found, %',fontsize=9.5,labelpad=1)
    ax.text(0,1.1,title,transform=ax.transAxes,fontsize=10.5,weight='semibold',va='bottom');ax.text(0,1.025,note,transform=ax.transAxes,fontsize=9.5,va='bottom');return ax
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];M=pd.read_parquet('work/o_organisms.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});M=M[(M.share>=.8)&M.set.str.contains('mammal')];C=E[E['c1.5']==E.cub_t33]
    fig=page(141,156);w=58;N=lambda q:int(sum(o.sum() for o in tab(q).values()));f=lambda n:f'{n:,}'.replace(',','\u2009')
    for q,x,y,t,a in ((E[E.half==0],11,86,'a  Carvings, open half',''),(E[E.half==1],80,86,'b  Carvings, sealed half',''),(C,11,10,'c  Carvings, no joint in doubt',''),(M,80,10,'d  Living mammals','')):
        e=explained(tab(q),LAW);panel(fig,x,y,w,q,t,f'{f(N(q))} figures, the count explains {100*e:.0f} %',x<50,y<50);print(t,N(q),round(e,3))
    fig.axes[0].text(.115,.52,'one axis',ha='right',va='bottom',fontsize=9.5);fig.savefig('work/figs/count.pdf');fig.savefig('work/figs/count.png',dpi=130)
