"""Given the joints, is the way they are strung together as the count has it? Close joints are kept merged, so no joint is in doubt. G against tables thrown by the count inside each class; places kept whole for the second luck."""
import sys;sys.path.insert(0,'work')
from a26_clean import *
def table_of(E):
    r=[]
    for k,c,p in zip(E.k_t33,E['c1.0'],E.place):
        q=KEY.get((k,cn(c)))
        if q and q[0] in pos: r.append((pos[q[0]],q[1],p))
    return pd.DataFrame(r,columns=['s','j','place'])
PR={i:(lambda d:(2.**-d)/(2.**-d).sum())(ST[s]) for i,s in enumerate(names)}
def G(R):
    g=0;tv=0
    for s,x in R.groupby('s').j: o=np.bincount(x,minlength=len(PR[s]));e=o.sum()*PR[s];m=o>0;g+=2*(o[m]*np.log(o[m]/e[m])).sum();tv+=np.abs(o-e).sum()/2
    return g,tv
def test2(name,E,B=400,seed=3):
    R=table_of(E);n=len(R)
    if n<40: return
    g,tv=G(R);rng=np.random.default_rng(seed);N=R.groupby('s').size();b=[]
    for _ in range(B):
        q=0;t=0
        for s,m in N.items(): o=rng.multinomial(m,PR[s]);e=m*PR[s];z=o>0;q+=2*(o[z]*np.log(o[z]/e[z])).sum();t+=np.abs(o-e).sum()/2
        b.append((q,t))
    b=np.array(b);p=((b[:,0]>=g).sum()+1)/(B+1);xm=sum((np.bincount(x,minlength=len(PR[s]))*(ST[names[s]]-ST[names[s]].min()>1e-9)).sum() for s,x in R.groupby('s').j);em=sum(m*PR[s][ST[names[s]]-ST[names[s]].min()>1e-9].sum() for s,m in N.items())
    print(f'{name:26s} n {n:5d} classes {len(N):3d} | of 100, to change {100*tv/n:5.1f} luck {100*b[:,1].mean()/n:5.1f} [{100*np.percentile(b[:,1],2.5)/n:.1f}-{100*np.percentile(b[:,1],97.5)/n:.1f}] | G {g:7.1f} luck {b[:,0].mean():7.1f} p {p:.3f} | with a mirror more {xm:5.0f} count {em:7.1f}',flush=True);return dict(n=n,tv=100*tv/n,luck=100*b[:,1].mean()/n,p=p,found=int(xm),exp=float(em))
if __name__=='__main__':
    E=pd.read_pickle('work/E.pkl');E['place']=E.place.astype(str);E=E[E.k_t33.between(6,12)];M=lambda *a:E.mclass.isin(a);D=pd.read_parquet('work/D.parquet',columns=['id','i','mclass']).set_index('i')
    print(E.columns.tolist());print(E.mclass.value_counts().head(12).to_dict())
    for a,x in {'all':E,'clear':E[E.clear],'in doubt':E[~E.clear],'painted':E[E.technique=='painting'],'people':E[M('anthropomorph')],'goats':E[M('caprid')],'other four-legged':E[M('quadruped_other')],'ships':E[M('bronze_age_ship')],'geometric':E[M('geometric','geometric_spiral')],'scenes':E[M('scene_composite')],'unclassified':E[M('unclassified_motif')],'without the Brandberg':E[E.country!='NA']}.items(): test2(a,x)
