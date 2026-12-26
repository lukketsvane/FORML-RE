"""The rule with a memory, tested on steps nobody has looked at. usage: again_test.py <steps.pkl> <finished.parquet> <out.json>"""
import sys,json;sys.path.insert(0,'work')
from base import *;from again3 import shares2,fit2;from steps import fit;from choice import design,logit;from order import fit_m;from lag import lags
def chosen(H):
    """per step: inner, beside, on for the stretch that was chosen"""
    R=np.array([[r[1:4] for r in R if r[4]==1][0] if sum(r[4] for r in R)==1 else (np.nan,)*3 for R in H.R],float);return H.assign(inner=R[:,0],beside=R[:,1],on=R[:,2])
def resample(H,f,rng,B=300):
    G=H.groupby('key').indices;K=list(G);v=[f(H.iloc[np.concatenate([G[K[i]] for i in rng.integers(len(K),size=len(K))])]) for _ in range(B)];return [float(x) for x in np.percentile(v,[2.5,97.5])]
def turn(q): return float(np.degrees(np.median(np.abs((q.dir-q.dir0+np.pi)%(2*np.pi)-np.pi))))
def like(q): return float(np.corrcoef(np.log(q.len.clip(lower=.01)),np.log(q.len0.clip(lower=.01)))[0,1])
if __name__=='__main__':
    rng=np.random.default_rng(5);H=chosen(pd.read_pickle(sys.argv[1]));H=H[(H.k>=4)&H.inner.notna()].reset_index(drop=True);A=H[H.known==1].reset_index(drop=True);r={'steps':len(H),'sketches':int(H.key.nunique()),'steps with the last limb known':len(A)}
    fa=lambda q:fit(q.k.to_numpy(float),(q.inner==1).to_numpy());r['alpha of steps']=float(fa(H));r['alpha of steps, 95%']=resample(H,fa,rng);r['inner seen']=float(H.inner.mean());r['inner by equal chance']=float(((H.k-3)/(2*H.k-3)).mean())
    r['inner by length']=float(np.mean([sum(x[0] for x in R if x[1]==1)/sum(x[0] for x in R) for R in H.R]))
    fb=lambda q:fit_m(q.k.to_numpy(float),(q.beside==1).to_numpy());r['m']=float(fb(A));r['m, 95%']=resample(A,fb,rng)
    r['beside by k']={int(k):dict(seen=float(g.beside.mean()),chance=2/(2*k-3),n=len(g)) for k,g in A.groupby('k') if k<=9};m,n=fit2(A.k.to_numpy(float),np.where(A.beside==1,1,np.where(A.on==1,2,0)));r['beside']=float(m);r['on']=float(n)
    q=lags(H);r['by lag']=[dict(ago=int(x.ago),n=int(x.n),times=float(x.beside/x.chance),beside=float(x.beside),chance=float(x.chance)) for x in q.itertuples()];t1,t2=r['by lag'][0]['times'],r['by lag'][1]['times']
    b,e=A[A.beside==1],A[(A.beside==0)&(A.on==0)];r['length like the last']=dict(beside=like(b),elsewhere=like(e));r['turn from the last']=dict(beside=turn(b),elsewhere=turn(e));r['n beside, elsewhere']=[len(b),len(e)]
    c=['length','inner','beside','on'];X,g,y=design(A,c);z,l,V=logit(X,g,y);r['choice']={q:[float(u),float(1.96*s)] for q,u,s in zip(c,z,np.sqrt(np.diag(V)))}
    P=shares2(12,m,n);T=pd.read_parquet(sys.argv[2]).rename(columns={'k':'k_t33','cub':'cub_t33'});T=T[T.share>=.8];O=tab(T);a=fit_alpha(O);r['finished sketches']=dict(n=int(sum(o.sum() for o in O.values())),alpha=a,by_steps=explained(O,P),law=explained(O,LAW),by_alpha=explained(O,grow(a,12)))
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];r['carvings']={f:dict(by_steps=explained(tab(q),P),law=explained(tab(q),LAW)) for f,q in [('all',E)]+[(f,E[E.family==f]) for f in ('human','animal','vessel')]}
    w=r['turn from the last'];s=r['length like the last'];t=r['finished sketches'];v=r['carvings'];r['verdict']={'A where':.45<=r['alpha of steps']<=.55,'B beside':r['m']>=.2 and all(x['seen']>x['chance'] for k,x in r['beside by k'].items() if 4<=k<=8),'C one limb long':t1>=1.4 and .75<=t2<=1.25,'D not length':z[2]-1.96*np.sqrt(V[2,2])>.7,'E the same again':w['beside']<w['elsewhere']/2 and s['beside']>s['elsewhere'],'F from steps to forms':t['by_steps']>t['law'] and v['all']['by_steps']>=.96}
    r['verdict']={k:bool(x) for k,x in r['verdict'].items()};json.dump(r,open(sys.argv[3],'w'),indent=1);print(json.dumps({k:(round(x,3) if isinstance(x,float) else x) for k,x in r.items()},indent=None,default=str))
