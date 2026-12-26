"""Score the count on figures with crowded joints left open. half 0 is exploration, half 1 the sealed test."""
import sys,json;sys.path.insert(0,'work')
from openjoints import *
ONE={k:np.array([forms(k,True).index(c) for c in forms(k,True) if (lambda A:sum(1 for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2)==2)(parse(c))]) for k in range(6,13)}
def rows(w):
    P={}
    for k in range(6,13): v=np.zeros(len(LAW[k]));v[ONE[k]]=1.;P[k]=w*v/v.sum()+(1-w)*LAW[k]
    return P
def summary(name,E,B=0,rng=None,verbose=True):
    r={}
    for c in ('c1.0','c1.5','c2.0'):
        O=seen(E,c);n=int(sum(o.sum() for o in O.values()))
        if n<30: continue
        C=chances(LAW);al=fit1(lambda a:loglik(O,chances(grow(a,12))),0.,1.,24);w=fit1(lambda w:loglik(O,chances(rows(w))),0.,.98,24)
        r[c]=dict(n=n,count=explained(O,C),alpha=al,by_alpha=explained(O,chances(grow(al,12))),yule=explained(O,chances(grow(0.,12))),w=w,by_w=explained(O,chances(rows(w))),misplaced=misplaced(O,C),misplaced_w=misplaced(O,chances(rows(w))),chance=float(sampling(O,C,np.random.default_rng(1),40).mean()))
        if verbose: print(f'{name:22s} {c} '+' '.join(f'{a} {b:.3f}' if isinstance(b,float) else f'{a} {b}' for a,b in r[c].items()),flush=True)
    return r
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];h=int(sys.argv[1]);E=E[E.half==h];out={}
    print('axis forms',{k:len(v) for k,v in ONE.items()})
    for n,q in [('all',E),('human',E[E.family=='human']),('person',E[E.mclass=='anthropomorph']),('animal',E[E.family=='animal']),('vessel',E[E.family=='vessel']),('symbol',E[E.family=='symbol']),('painted',E[E.technique=='painting']),('not painted',E[E.technique!='painting'])]: out[n]=summary(n,q)
    json.dump(out,open(f'work/openjoints{h}.json','w'),indent=1)
