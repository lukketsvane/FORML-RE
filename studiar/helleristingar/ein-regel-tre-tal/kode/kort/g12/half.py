"""What is the half made of? All clear figures from rock together have a fork weigh .48. Is that one weight for all, or a crowd in which some were held to a row and the rest came by the count? Seen when everything was open."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
from weight import *
ROW=np.concatenate([PAIR[k]==2 for k in K]);C=np.concatenate([LAW[k] for k in K]);H=np.arange(0,.951,.01);EACH=np.concatenate([np.full(len(CODE[k]),k) for k in K])
BOTH=np.log(np.maximum(H[:,None,None]*ROW+(1-H[:,None,None])*T[None],1e-300))      # held share, weight of a fork among the rest, form
def fits(X):
    """gain over the bare count, for one weight; for held rows and the rest by the count; for both"""
    z=np.log(np.maximum(C,1e-300))@X;a=LT@X;b=BOTH[:,ONE]@X;c=BOTH@X;i,j=np.unravel_index(np.argmax(c),c.shape);return dict(one=W[np.argmax(a)],gain_one=a.max()-z,held=H[np.argmax(b)],gain_held=b.max()-z,held2=H[i],rest=W[j],gain_both=c.max()-z)
def draws(q,by,B=1000,seed=5):
    G=np.array([vec(q.iloc[j]) for j in q.groupby(by).indices.values()]);r=np.random.default_rng(seed);return G,pd.DataFrame([fits(G[r.integers(len(G),size=len(G))].sum(0)) for _ in range(B)])
lim=lambda s:'%.2f to %.2f'%tuple(np.percentile(s,[2.5,97.5]))
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[E.k_t33.between(6,12)&(E['c1.0']==E.cub_t33)].reset_index(drop=True)
S=pd.read_parquet('work/o_sketch_open.parquet');S=S[(S.share>=.8)&S.k_t33.between(6,12)&(S['c1.0']==S.cub_t33)].reset_index(drop=True);KNOWN=['bronze_age_ship','caprid','quadruped_other','anthropomorph','hunter_warrior']
Z=[('all clear figures from rock',E,'by'),('without ships, goats, four-legged and people',E[~E.catalogue.isin(KNOWN)].reset_index(drop=True),'by'),('not told what they show',E[E.mclass=='unclassified_motif'].reset_index(drop=True),'by'),('goats',E[E.mclass=='caprid'].reset_index(drop=True),'by'),('ships',E[E.mclass=='bronze_age_ship'].reset_index(drop=True),'by'),('sketches on a screen',S,'set')]
def job(n,q,by):
    X=vec(q);f=fits(X);G,b=draws(q,by);out=[f"{n}: {len(q)} figures, {len(G)} places",f"   one weight {f['one']:.2f} ({lim(b.one)}): {f['gain_one']:.1f} better than the count",f"   {100*f['held']:.0f} of 100 held to a row ({lim(b.held)}), the rest by the count: {f['gain_held']:.1f} better; better than one weight in {100*(b.gain_held>b.gain_one).mean():.0f} of 100 draws of places",f"   both: held {f['held2']:.2f} ({lim(b.held2)}), and a fork weighs {f['rest']:.2f} ({lim(b.rest)}) in the rest: {f['gain_both']:.1f} better"]
    q0=f['held'];w0=T[int(np.argmin(abs(W-f['one'])))];rows=[]
    for k in K:
        x=X[SL[k]];n_=x.sum();r=ROW[SL[k]]
        if n_: p=C[SL[k]][r].sum();rows.append(f"{k}: {int(x[r].sum())} of {int(n_)} (held {n_*(q0+(1-q0)*p):.0f}, one weight {n_*w0[SL[k]][r].sum():.0f}; held share by itself {(x[r].sum()/n_-p)/(1-p):.2f})")
    out.append('   rows, by limbs  '+'; '.join(rows));y=X*~ROW;tot=0;line=[]
    P=lambda t:np.concatenate([y[SL[k]].sum()*(t[SL[k]]*~ROW[SL[k]])/max((t[SL[k]]*~ROW[SL[k]]).sum(),1e-300) for k in K]);big=np.concatenate([np.full(len(CODE[k]),k>=8) for k in K])
    F=np.concatenate([PAIR[k] for k in K]);a,b_=P(C),P(w0);line=[f"{g} forks {int(y[(F==g)&big].sum())} (count {a[(F==g)&big].sum():.0f}, one weight {b_[(F==g)&big].sum():.0f})" for g in (3,4,5,6)];ly=lambda t:float((y[big&(y>0)]*np.log(np.maximum(P(t),1e-300)/np.maximum(np.concatenate([np.full(len(CODE[k]),max(y[SL[k]].sum(),1)) for k in K]),1))[big&(y>0)]).sum())
    out.append('   not rows, eight limbs or more  '+'; '.join(line)+f"; the count is {ly(C)-ly(w0):.1f} better there");return '\n'.join(out)
if __name__=='__main__': print(*Parallel(3)(delayed(job)(*z) for z in Z),sep='\n')
