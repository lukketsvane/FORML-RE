"""Expected number of forms not found, 4-16 limbs, all usable figures: other laws, and figures of one place that resemble each other."""
import sys;sys.path.insert(0,'work')
from price import *
from a18_w import Mn,Mo
E=pd.read_pickle('work/E.pkl');E['place']=E.place.astype(str);KS=range(4,17);C=E[E.clear]
ROW={k:np.array([r['row'] for r in T[k]]) for k in KS};P0={k:np.array([r['p'] for r in T[k]]) for k in KS}
def law16(w):
    P={4:np.ones(1)}
    for k in range(4,16): M=w*Mn[k]+Mo[k];P[k+1]=P[k]@(M/M.sum(1)[:,None])
    return P
def surplus(X):
    """count, with the share of rows as found for every number of limbs"""
    P={}
    for k in KS:
        r=X.row[X.k_t33==k].mean();q=P0[k].copy()
        if (~ROW[k]).any(): q[ROW[k]]=r;q[~ROW[k]]*=(1-r)/P0[k][~ROW[k]].sum()
        P[k]=q
    return P
lay=np.concatenate([[int(r['size']+1e-9) for r in T[k]] for k in KS])
def sim(P,X,theta=None,B=400,seed=2):
    """theta: each figure copies an earlier one of its place with equally many limbs with chance n/(n+theta)"""
    rng=np.random.default_rng(seed);out=[]
    grp={k:X[X.k_t33==k].groupby('place').size().values for k in KS}
    for _ in range(B):
        z=[]
        for k in KS:
            if theta is None: n=int(grp[k].sum())
            else:
                # number of independent draws: new tables in the urn, place by place
                g=grp[k];n=0
                for j in range(g.max()): m=int((g>j).sum());n+=rng.binomial(m,theta/(theta+j))
            z.append(rng.multinomial(n,P[k])==0)
        out.append(np.bincount(lay,weights=np.concatenate(z),minlength=16))
    return np.array(out)
# how much more alike are figures of one place, same limbs? leave rows aside
def alike(X):
    s=n=0;e=0
    for k in range(8,17):
        x=X[(X.k_t33==k)&~X.row];p=np.bincount(x.ix,minlength=len(T[k]))/len(x);base=(p**2).sum()
        for _,g in x.groupby('place'):
            m=len(g)
            if m>1: c=np.bincount(g.ix);s+=(c*(c-1)/2).sum();n+=m*(m-1)/2;e+=base*m*(m-1)/2
    return s/n,e/n,n
if __name__=='__main__':
    for nm,X in(('all usable',E),('clear',C)):
        a,b,n=alike(X);th=(1-a)/(a-b) if a>b else np.inf;print(nm,'same form, same place %.3f, any place %.3f, pairs %d -> urn theta %.1f'%(a,b,n,th))
        obs=[]
        o=np.concatenate([np.bincount(X.ix[X.k_t33==k],minlength=len(T[k]))==0 for k in KS]);O=np.bincount(lay,weights=o,minlength=16)
        print('   found: not found by layer',O[3:13].astype(int).tolist(),int(O[15]),'total',int(O.sum()))
        L={'count':P0,'count, rows as found':surplus(X),'w .48':law16(.48),'w .74':law16(.74),'w .78, rows as found':None}
        q=law16(.78);r=surplus(X);L['w .78, rows as found']={k:np.where(ROW[k],r[k],q[k]*(1-r[k][ROW[k]].sum())/max(q[k][~ROW[k]].sum(),1e-300)) for k in KS}
        for t in((None,th) if np.isfinite(th) else (None,)):
            for l,P in L.items():
                S=sim(P,X,t,300);t_=S.sum(1);print('   %-22s %-12s not found %.0f [%.0f-%.0f] | layers 3-12: %s'%(l,'independent' if t is None else 'places alike',t_.mean(),*np.percentile(t_,[2.5,97.5]),' '.join('%.0f'%v for v in S.mean(0)[3:13])),flush=True)
