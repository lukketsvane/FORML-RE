"""A ship, copied fifteen times. In every copy one limb is left out (grey) and one put in (cut free). Above, the new limb goes anywhere; below, beside another limb."""
import sys;sys.path.insert(0,'work')
from throw import *
from draw import *
from weight import PAIR,IX
K=8
def comb(r,B=.05):
    x=np.linspace(-.5,.5,60);C=np.c_[x,-.11*(4*x*x-1)];g=Grow(r,B=B,C=C)
    for a in np.linspace(.2,.8,K-2):
        # one limb after the other along the hull
        j=max(range(len(g.E)),key=lambda j:g.E[j][0][:,0].max() if abs(g.E[j][0][0,0]-g.E[j][0][-1,0])>.02 else -9);C,u,v=g.E[j];i=int(np.argmin(abs(C[:,0]-(-.5+a))));i=min(max(i,1),len(C)-2);d=C[i+1]-C[i-1];th=np.arctan2(d[1],d[0]);th=th if d[0]>0 else th+np.pi;g.put(j,i,bent(C[i],th-np.pi/2+r.normal(0,.05),.3,r.normal(0,.05)),C)
    return g
def chain(kind,sd,n=16):
    r=np.random.default_rng([12,sd]);g=comb(r);S=[(g.copy(),None)]
    while len(S)<n:
        for t in range(80):
            h=g.copy();T=[x for x in h.T if kind=='any' or x>1 and x!=h.last];lost=h.lose(T[int(r.integers(len(T)))])
            ok=h.any(L=(.2,.36),gap=1.5,tries=120) if kind=='any' else (lambda q:(setattr(h,'last',q),h.beside(step=r.uniform(2.3,3.4)))[1])(int(r.choice([x for x in h.T if x>1])))
            X=np.vstack([e[0] for e in h.E])
            if ok and abs(X[:,0]).max()<.53 and abs(X[:,1]+.06).max()<.5 and np.ptp(X[:,0])>.7: g=h;S.append((g.copy(),lost));break
        else: return None
    return S
code8=lambda g:int(PAIR[K][IX[K][code(g)]])
if __name__=='__main__':
    a,b=[int(x) for x in sys.argv[1:3]] if len(sys.argv)>2 else (1,1);W=141;fig=page(W,71);ax=canvas(fig);y=71
    for kind,sd,t in (('any',a,'The new limb goes anywhere'),('beside',b,'The new limb goes beside another')):
        S=None
        while S is None: S=chain(kind,sd);sd+=1
        print(kind,'seed',sd-1,'pairs in each copy',[code8(g) for g,_ in S],'on one line',sum(code8(g)==2 for g,_ in S));ax.text(0,y-.4,t,fontsize=9.4,va='top',style='italic')
        for i,(g,lost) in enumerate(S): g.show(ax,8.8+17.6*(i%8),y-11.4-14.4*(i//8),14.6,i+20*(kind=='any'),frame=(np.array([0,-.06]),1.12),new=g.last if i else None,gone=lost,rough=1.2,edge=.7,N=500)
        y-=36.5
    fig.savefig('work/figs/chain.pdf');fig.savefig('work/figs/chain.png',dpi=150)
