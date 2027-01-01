"""Distance in plain units, clear figures only: how many figures of 100 would have to change form to give the counted shares, against what chance alone gives in a sample of that size. Also with a share of rows."""
import sys,json,pickle;sys.path.insert(0,'work')
from base import *;from openjoints3 import rows
def mis(O,P): return float(misplaced(O,P))
def chance(N,P,rng,B=400):
    v=[mis({k:rng.multinomial(N[k],P[k]).astype(float) for k in N},P) for _ in range(B)];return [float(np.mean(v)),float(np.percentile(v,97.5))]
if __name__=='__main__':
    rng=np.random.default_rng(6);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8];K=pd.read_parquet('work/o_sketch_open.parquet');T=pd.read_parquet('work/signs_sym.parquet');Y=grow(1e-6,12)
    G=[('all',E),('people',E[E.mclass=='anthropomorph']),('painted',E[E.technique=='painting']),('four-legged',E[E.mclass=='quadruped_other']),('geometric',E[E.mclass=='geometric']),('goats',E[E.mclass=='caprid']),('ships',E[E.mclass=='bronze_age_ship']),('mammals',M[M.set.str.contains('mammal')]),('other animals',M[~M.set.str.contains('mammal|plant')]),('chairs',pd.read_parquet('work/o_chairs_open.parquet')),('blots',pd.DataFrame(pickle.load(open('work/moreblobs.pkl','rb')),columns=['k_t33','cub_t33','c1.0','c1.5'])),('sketches',K[K.share>=.8]),('signs',T[T.set.isin(['hiero','games','mdi'])])];R={}
    for n,q in G:
        q=q[q.k_t33.between(6,12)]
        for c,z in (('read',q),('clear',q[q['c1.0']==q.cub_t33]),('strict',q[q['c1.5']==q.cub_t33])):
            if len(z)<20: continue
            O=tab(z);N={k:int(o.sum()) for k,o in O.items() if o.sum()>0};O={k:O[k] for k in N};w=fit1(lambda w:loglik(O,rows(w)),0.,.98,50);P=rows(w)
            R.setdefault(n,{})[c]=dict(n=int(sum(N.values())),count=mis(O,LAW),chance=chance(N,LAW,rng),w=float(w),rows=mis(O,P),chance_rows=chance(N,P,rng),score=float(explained(O,LAW)),score_rows=float(explained(O,P)))
        print(n,{c:(v['n'],'count %.1f (chance %.1f, %.1f)'%(100*v['count'],100*v['chance'][0],100*v['chance'][1]),'w %.2f'%v['w'],'rows %.1f (chance %.1f, %.1f)'%(100*v['rows'],100*v['chance_rows'][0],100*v['chance_rows'][1]),'score %.2f %.3f'%(v['score'],v['score_rows'])) for c,v in R[n].items()},flush=True)
    json.dump(R,open('work/dist.json','w'),indent=1)
