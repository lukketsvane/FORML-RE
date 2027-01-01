"""Two kinds of figure. A share w is built by repeating (each limb beside the last with chance m1, else anywhere); the rest by the count. (w, m1) from the order of strokes in sketches, tested on finished forms."""
import sys,json;sys.path.insert(0,'work')
from mix import *;from scipy.optimize import minimize
from functools import lru_cache
@lru_cache(None)
def sh(m): return shares(12,m)
def two(w,m1): s=sh(round(float(m1),3));return {k:w*s[k]+(1-w)*LAW[k] for k in range(6,13)}
def fit2(O):
    best=max(((loglik(O,two(w,m)),w,m) for m in np.arange(.3,1.,.1) for w in np.arange(.02,1.,.07)));_,w,m=best
    best=max(((loglik(O,two(a,b)),a,b) for b in np.clip(np.arange(m-.08,m+.081,.04),0,.98) for a in np.clip(np.arange(w-.06,w+.061,.015),0,1)));return best[1],best[2]
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];C=E[E['c1.5']==E.cub_t33];o={}
    def T(f): t=pd.read_parquet(f'work/{f}.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});return t[t.share>=.8]
    G=[('sketches 1-60',T('o_sketch')),('sketches 61-120',T('o_new')),('carvings',E),('half 0',E[E.half==0]),('half 1',E[E.half==1])]+[(f,E[E.family==f]) for f in ('human','animal','vessel','symbol')]+[('no joint in doubt',C)]
    for n,q in G:
        O=tab(q);w,m=fit2(O);a=fw(O);o[n]=dict(n=int(sum(x.sum() for x in O.values())),law=explained(O,LAW),from_strokes=explained(O,two(.427,.592)),w=float(w),m1=float(m),fitted=explained(O,two(w,m)),one_axis=float(a),with_one_axis=explained(O,mix(a)));print(f'{n:18s}',{k:round(float(v),3) for k,v in o[n].items()},flush=True)
    json.dump(o,open('work/rows.json','w'),indent=1)
