"""Open joints, two nulls: (a) stretches closed at random; (b) only the arrangement, with the sizes of all joints given. What a true count would score on tables this sparse."""
import sys,json;sys.path.insert(0,'work')
from openjoints_run import *
from law import aut
from math import factorial
@lru_cache(None)
def sizes(k,m):
    """group open forms by the list of joint sizes"""
    N=table(k)[m][0];g={}
    for i,s in enumerate(N): g.setdefault(tuple(sorted(len(v) for v in parse(s).values() if len(v)>2)),[]).append(i)
    return g
def split(O):
    """by (k, joint sizes): counts, and the count's chances k!/|Aut S| within the class; classes with one form say nothing"""
    o2={};p2={}
    for (k,m),o in O.items():
        N=table(k)[m][0]
        for d,I in sizes(k,m).items():
            if len(I)<2 or o[I].sum()==0: continue
            w=np.array([1/aut(N[i]) for i in I]);o2[(k,d)]=o[I];p2[(k,d)]=w/w.sum()
    return o2,p2
def truth(O,P,B=40,seed=2):
    rng=np.random.default_rng(seed);s=[]
    for _ in range(B): s.append(explained({a:rng.multinomial(int(o.sum()),P[a]).astype(float) for a,o in O.items()},P))
    return float(np.mean(s)),float(np.percentile(s,5))
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];E=E[E.half==int(sys.argv[1])]
    for n,q in [('all',E),('human',E[E.family=='human']),('animal',E[E.family=='animal']),('vessel',E[E.family=='vessel']),('symbol',E[E.family=='symbol']),('painted',E[E.technique=='painting']),('not painted',E[E.technique!='painting'])]:
        for c in ('c1.0','c1.5'):
            O=seen(q,c);C=chances(LAW);t=truth(O,C);o,p=split(O);m=int(sum(x.sum() for x in o.values()));t2=truth(o,p)
            print(f'{n:12s} {c} random closing: score {explained(O,C):.3f} (a true count {t[0]:.3f}) misplaced {misplaced(O,C):.3f} chance {sampling(O,C,np.random.default_rng(1),40).mean():.3f} | sizes given: n {m:5d} classes {len(o):3d} score {explained(o,p):.3f} (true {t2[0]:.3f}, 5% {t2[1]:.3f}) misplaced {misplaced(o,p):.3f} chance {sampling(o,p,np.random.default_rng(1),40).mean():.3f}',flush=True)
