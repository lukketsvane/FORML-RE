"""Whims and habits. Two hundred makers each draw a figure with ten limbs. Above, each limb is wished anew, on the body (an inner stretch) or on another limb, so that all stretches come out alike. Below, 35 makers of 100 want every limb on the body, and 65 never."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
from draw import *
import cut,mlib
from joblib import Parallel,delayed
GREY='#9d9d9d';W=141;COL=20;ROW=5;CW=W/COL;RH=8.2;TOP=7.;GAP=5.
def grow(k,r,want=None):
    """want: None, a new wish for every limb; True, always the body; False, never"""
    A={0:[4],1:[4],2:[5],3:[5],4:[0,1,5],5:[2,3,4]}
    for n in range(5,k+1):
        S=[(u,v) for u in A for v in A[u] if u<v];I=[e for e in S if len(A[e[0]])>1 and len(A[e[1]])>1];L=[e for e in S if e not in I];w=(r.random()<len(I)/len(S)) if want is None else want;E=I if w else L;u,v=E[r.integers(len(E))]
        x=max(A)+1;A[u][A[u].index(v)]=x;A[v][A[v].index(u)]=x;A[x]=[u,v,x+1];A[x+1]=[x]
    return A
pairs=lambda A:sum(1 for u in A if len(A[u])>1 and sum(len(A[v])==1 for v in A[u])==2)
def one(A,s):
    r=np.random.default_rng(s);q=cut.lay(A,r,tries=1500,w=(.036,.044),shape=.95)
    while q is None: q=cut.lay(A,r,tries=1500,w=(.03,.036))
    P,*_=cut.trace(q[0],q[1],r,N=600,rough=1.2);return P
if __name__=='__main__':
    SD=int(sys.argv[1]) if len(sys.argv)>1 else 1;r=np.random.default_rng(SD);F=[grow(10,r) for _ in range(100)];H=[grow(10,r,i<35) for i in range(100)]
    big=lambda want,n:np.mean([pairs(grow(10,np.random.default_rng(9*i),want if want is None else (i%100<35)))==2 for i in range(n)]);print('rows of 100: fresh',sum(pairs(a)==2 for a in F),'kept',sum(pairs(a)==2 for a in H),'| of many: fresh %.3f kept %.3f'%(big(None,6000),big(1,6000)))
    hh=2*(TOP+ROW*RH)+GAP;fig=page(W,hh);ax=canvas(fig);y=hh
    for G,t in ((F,'a new wish for every limb'),(H,'one wish, kept to the end')):
        G=sorted(G,key=lambda a:pairs(a)!=2);n=sum(pairs(a)==2 for a in G);P=Parallel(3)(delayed(one)(a,1000*SD+i) for i,a in enumerate(G));ax.text(0,y-3.6,t,fontsize=9.2,style='italic',ha='left',va='baseline');ax.text(W,y-3.6,f'{n} rows of 100',fontsize=9.2,ha='right',va='baseline')
        for i,(a,p) in enumerate(zip(G,P)): c,w=i%COL,i//COL;ax.add_patch(PathPatch(cut.path([q*6.9+[(c+.5)*CW,y-TOP-(w+.5)*RH] for q in p]),facecolor=GREY if pairs(a)==2 else INK,edgecolor='none'))
        y-=TOP+ROW*RH+GAP
    fig.savefig('work/figs/whims.pdf');fig.savefig('work/figs/whims.png',dpi=200);print(os.path.getsize('work/figs/whims.pdf')//1000,'kB',hh)
