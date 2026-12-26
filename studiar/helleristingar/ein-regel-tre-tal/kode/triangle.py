"""Three rules, two free numbers. Every kind of figure as a mixture of figures grown at the ends only, figures grown anywhere (the count) and figures with every limb on one line. Clear figures with 6 to 12 limbs; intervals from resampled sites, words or things."""
import sys,json;sys.path.insert(0,'work')
from ruler3 import *
KK=range(6,13);OLD='--catalogue' in sys.argv          # with the catalogue's names as they stand, unchecked
ENDS=grow(1e-9,12)
def row(k):
    p=np.zeros(len(LAW[k]));r=np.atleast_1d(ONE_[k]);p[r]=1/len(r);return p
B3={k:np.stack([np.asarray(ENDS[k],float),np.asarray(LAW[k],float),row(k)]) for k in KK}          # rows: ends, anywhere, again
def best(O):
    """the likeliest shares, exactly. The log-likelihood is concave, so its top lies in a corner, on an edge or inside, and each is looked up by itself"""
    o=np.concatenate([O[k] for k in KK]);P=np.concatenate([B3[k] for k in KK],1);use=o>0;o=o[use];P=P[:,use];L=lambda s:float((o*np.log(np.maximum(s@P,1e-300))).sum());C=list(np.eye(3))
    for i,j in ((0,1),(0,2),(1,2)):
        lo,hi,d=0.,1.,P[i]-P[j]
        for _ in range(50):
            t=(lo+hi)/2
            if (o*d/np.maximum(P[j]+t*d,1e-300)).sum()>0: lo=t
            else: hi=t
        s=np.zeros(3);s[i],s[j]=t,1-t;C.append(s)
    s=np.ones(3)/3
    for _ in range(80):                                   # inside: Newton's method, held back from the edges
        R=(P[:2]-P[2])/(s@P);H=(R*o)@R.T;d=np.linalg.solve(H+1e-10*np.trace(H)*np.eye(2),R@o);d=np.append(d,-d.sum());neg=d<0;a=min(1.,.95*float((s[neg]/-d[neg]).min())) if neg.any() else 1.;f=L(s)
        while a>1e-12 and L(s+a*d)<f: a/=2
        s=s+a*d
        if abs(a*d).max()<1e-10: break
    s=max(C+[s],key=L);return s,L(s)
def off(O,s):
    """of 100 figures, how many would have to change form before the shares were as the mixture says; and what chance gives"""
    N=sum(O[k].sum() for k in KK);return 100*sum(.5*abs(O[k]-O[k].sum()*(s@B3[k])).sum() for k in KK)/N
def chance(O,s,rng,B=200): return float(np.mean([off({k:rng.multinomial(int(O[k].sum()),(s@B3[k])/(s@B3[k]).sum()).astype(float) if O[k].sum() else O[k] for k in KK},s) for _ in range(B)]))
def kind(name,q,by,B=400,seed=5):
    q=q[q.k_t33.between(6,12)&(q['c1.0']==q.cub_t33)].reset_index(drop=True)
    if len(q)<20: return name,None
    O=tab(q);s,L=best(O);rng=np.random.default_rng(seed);g=list(q.groupby(by).indices.values()) if by else [np.array([i]) for i in range(len(q))];b=[]
    for _ in range(B): i=np.concatenate([g[j] for j in rng.integers(len(g),size=len(g))]);b.append(best(tab(q.iloc[i]))[0])
    b=np.array(b);c=np.array([0,1.,0]);return name,dict(n=len(q),share=s.tolist(),lo=np.percentile(b,2.5,axis=0).tolist(),hi=np.percentile(b,97.5,axis=0).tolist(),boot=np.round(b,3).tolist(),off=off(O,s),off_chance=chance(O,s,rng),off_count=off(O,c),off_count_chance=chance(O,c,rng))
def jobs():
    D=pd.read_parquet('work/D.parquet');D['mclass']=D.catalogue if OLD else D.mclass;E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8];K=pd.read_parquet('work/o_sketch_open.parquet');T=pd.read_parquet('work/signs_sym.parquet')
    m=lambda c:E[E.mclass==c]
    return [('all',E,'by'),('people',m('anthropomorph'),'by'),('painted',E[E.technique=='painting'],'by'),('carved',E[E.technique!='painting'],'by'),('four-legged',m('quadruped_other'),'by'),('geometric',m('geometric'),'by'),('goats',m('caprid'),'by'),('ships',m('bronze_age_ship'),'by'),('deer',m('deer'),'by'),('elk',m('elk_moose'),'by'),('suns',m('sun_wheel'),'by'),('stupas',m('stupa'),'by'),('hunters',m('hunter_warrior'),'by'),('riders',m('rider'),'by'),('weapons',m('weapon'),'by'),
       ('mammals',M[M.set.str.contains('mammal')],None),('other animals',M[~M.set.str.contains('mammal|plant')],None),('plants',M[M.set.str.contains('plant')],None),('chairs',pd.read_parquet('work/o_chairs_open.parquet'),None),('blots',pd.DataFrame(pickle.load(open('work/moreblobs.pkl','rb')),columns=['k_t33','cub_t33','c1.0','c1.5']),None),('sketches',K[K.share>=.8],'set'),('signs',T[T.set.isin(['hiero','games','mdi'])],None)]
if __name__=='__main__':
    R={}
    for n,r in Parallel(4)(delayed(kind)(*j) for j in jobs()):
        if r: R[n]=r;f=lambda i:f"{100*r['share'][i]:3.0f} [{100*r['lo'][i]:.0f}-{100*r['hi'][i]:.0f}]";print(f"{n:14s} n {r['n']:5d}  ends {f(0):14s} anywhere {f(1):14s} again {f(2):14s} off {r['off']:.1f} (chance {r['off_chance']:.1f})  off the count {r['off_count']:.1f} ({r['off_count_chance']:.1f})",flush=True)
    json.dump(R,open('work/old_names/triangle.json' if OLD else 'work/triangle.json','w'))
