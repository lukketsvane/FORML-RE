"""Rub out every limb of a figure, and what is left is a figure again, with about a quarter as many. Grey, the limbs that go; black, what stays."""
import sys;sys.path.insert(0,'work')
from throw import *
from draw import *
def rub(g):
    """what is left when all limbs are gone: joints where only two lines still meet are healed"""
    T=set(g.T);E=[e for e in g.E if e[1] not in T and e[2] not in T];lost=[e[0] for e in g.E if e[1] in T or e[2] in T]
    while True:
        d={}
        for _,u,v in E: d.setdefault(u,[]).append(1);d.setdefault(v,[]).append(1)
        q=next((u for u in d if len(d[u])==2),None)
        if q is None: break
        (A,a,b),(D,c,e)=[x for x in E if q in x[1:]];E=[x for x in E if q not in x[1:]];P,a=(A,a) if b==q else (A[::-1],b);Q,e=(D,e) if c==q else (D[::-1],c);E.append((np.r_[P,Q[1:]],a,e))
    h=g.copy();h.E=E;d={}
    for _,u,v in E: d[u]=d.get(u,0)+1;d[v]=d.get(v,0)+1
    h.T=[u for u in d if d[u]==1];return h,lost
if __name__=='__main__':
    K=int(sys.argv[1]) if len(sys.argv)>1 else 36
    for sd in range(int(sys.argv[2]) if len(sys.argv)>2 else 0,400):
        g=throw(K,sd,B=.026)
        if g is None: continue
        a,l0=rub(g);b,l1=rub(a) if len(a.T)>=4 else (None,None)
        if 7<=len(a.T)<=11 and b is not None and 2<=len(b.T)<=4: break
    f=g.box();W,H=141,52;fig=page(W,H);ax=canvas(fig);S=45.
    for j,(x,h,lost,n) in enumerate(((23.5,a,l0,len(g.T)),(70.5,b,l1,len(a.T)),(117.5,b,None,len(b.T)))):
        B=g.B*(1+.25*j)
        if lost:
            P=trace([(0,0,C) for C in lost]+[(0,0,e[0]) for e in h.E],B,np.random.default_rng(j),N=1100,rough=1.1,frame=f)[0];ax.add_patch(PathPatch(path([p*S+[x,29.2] for p in P]),facecolor='#b0b0b0',edgecolor='none',zorder=2))
        P=trace([(0,0,e[0]) for e in h.E],B*1.04,np.random.default_rng(50+j),N=1100,rough=1.1,frame=f)[0];ax.add_patch(PathPatch(path([p*S+[x,29.2] for p in P]),facecolor=INK,edgecolor='none',zorder=3));ax.text(x,1.4,f'{n} limbs',fontsize=9.4,ha='center',va='center',style='italic')
    print('seed',sd,'limbs',len(g.T),len(a.T),len(b.T));fig.savefig('work/figs/rub.pdf');fig.savefig('work/figs/rub.png',dpi=150)
