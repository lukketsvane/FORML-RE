"""Would goats and ships still shun pairs if every inch, and not every stretch, had the same chance? Take each limb off a clear figure in turn and ask where on the rest it stood.
Chance of a stretch: weight w if it is a lone limb, times (its length) to the power q. q = 0 is the count's own rule, q = 1 gives every inch the same chance."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
import pickle,numpy as np,pandas as pd
TAU=.033
def tests(N,E):
    """for each limb: lengths of the stretches of the rest, which are lone limbs, and the stretch where the limb stood"""
    R={int(r[0]):float(r[3]) for r in N};ed={};inc={}
    for i,(u,v,L) in enumerate(E): u,v=int(u),int(v);ed[i]=(u,v,float(L));inc.setdefault(u,[]).append(i);inc.setdefault(v,[]).append(i)
    if any(len(x) not in (1,3) for x in inc.values()): return None
    tip={u for u in inc if len(inc[u])==1};k=len(tip)
    if k<6 or len(ed)!=2*k-3: return None
    oth=lambda i,u: ed[i][1] if ed[i][0]==u else ed[i][0];out=[]
    for i,(u,v,L) in ed.items():
        if not ((u in tip)^(v in tip)): continue
        b=v if u in tip else u;a=[j for j in inc[b] if j!=i];x,y=oth(a[0],b),oth(a[1],b);st=[];new=len(ed)
        S={j:e for j,e in ed.items() if j!=i and j not in a};S[new]=(x,y,ed[a[0]][2]+ed[a[1]][2]);nb={}
        for j,(p,q,l) in S.items(): nb.setdefault(p,[]).append((j,q));nb.setdefault(q,[]).append((j,p))
        ln=[];lone=[];ix=[]
        for j,(p,q,l) in S.items():
            t=[z for z in (p,q) if len(nb[z])==1]
            if t:
                t=t[0];c=q if t==p else p;l=max(l+R[t]-R[c],.5);lone.append(not any(len(nb[z])==1 for jj,z in nb[c] if jj!=j))
            else: lone.append(False)
            ln.append(max(l,.5));ix.append(j)
        out.append((np.array(ln,np.float32),np.array(lone),ix.index(new)))
    return out
def fit(X,by=None,B=0,seed=1):
    """log likelihood on a grid of w and q, summed over limbs, by figure"""
    lw=np.linspace(np.log(.05),np.log(8),52);Q=np.array([0,.25,.5,.75,1.,1.25,1.5]);G=np.zeros((len(X),len(Q),len(lw)))
    for f,o in enumerate(X):
        for ln,lone,s in o:
            z=np.log(ln/ln.sum())
            for qi,q in enumerate(Q):
                e=np.exp(q*z);a=e[~lone].sum();b=e[lone].sum();G[f,qi]+=q*z[s]+(lw if lone[s] else 0)-np.log(a+b*np.exp(lw))
        G[f]/=1.
    T=G.sum(0);i0=T[0].argmax();i1=T[4].argmax();qi,wi=np.unravel_index(T.argmax(),T.shape);zero=np.argmin(abs(lw))
    r=dict(n=len(X),w_stretch=np.exp(lw[i0]),w_inch=np.exp(lw[i1]),q=Q[qi],w=np.exp(lw[wi]),ll_count=T[0,zero],ll_stretch=T[0,i0],ll_inch1=T[4,zero],ll_inch=T[4,i1],ll_best=T.max())
    if B:
        g=np.unique(np.asarray(by).astype(str),return_inverse=True)[1];n=g.max()+1;P=np.zeros((n,)+T.shape);np.add.at(P,g,G);rng=np.random.default_rng(seed);b=[]
        for _ in range(B):
            t=np.tensordot(np.bincount(rng.integers(n,size=n),minlength=n).astype(float),P,1);a=np.unravel_index(t.argmax(),t.shape);b.append((np.exp(lw[t[0].argmax()]),np.exp(lw[t[4].argmax()]),Q[a[0]]))
        b=np.array(b);r['lim_stretch']=tuple(np.percentile(b[:,0],[2.5,97.5]).round(2));r['lim_inch']=tuple(np.percentile(b[:,1],[2.5,97.5]).round(2));r['lim_q']=tuple(np.percentile(b[:,2],[2.5,97.5]).round(2))
    return r
def show(n,r): print(f"{n:28s} n {r['n']:4d} | each stretch alike: w {r['w_stretch']:.2f} {r.get('lim_stretch','')} | each inch alike: w {r['w_inch']:.2f} {r.get('lim_inch','')} | best power of length {r['q']:.2f} {r.get('lim_q','')} with w {r['w']:.2f} | log L above the count: stretch {r['ll_stretch']-r['ll_count']:.0f}, inch with w=1 {r['ll_inch1']-r['ll_count']:.0f}, inch {r['ll_inch']-r['ll_count']:.0f}, best {r['ll_best']-r['ll_count']:.0f}",flush=True)
if __name__=='__main__':
    from base import *
    D=pd.read_parquet('work/D.parquet');D['row']=np.arange(len(D));E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];E=E[E['c1.0']==E.cub_t33];want=set(E.row);X={}
    import json;ids=json.load(open('work/ids.json'));assert list(D.id[:50])==ids[:50] and len(ids)==len(D)
    for a in range(4):
        for r in pickle.load(open(f'work/g/{a}.pkl','rb')):
            if r['i'] in want and 'm' in r:
                m=r['m'][TAU];t=tests(m['N'],m['E'])
                if t: X[r['i']]=t
    print('clear figures',len(E),'with every joint of three lines',len(X));pickle.dump(X,open('work/room_len.pkl','wb'))
