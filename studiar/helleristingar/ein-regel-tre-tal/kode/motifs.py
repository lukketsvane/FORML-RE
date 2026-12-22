"""Share of rows by motif, with intervals from resampled sites; and by continent, family, number of limbs."""
import sys,json;sys.path.insert(0,'work')
from mix import *
rng=np.random.default_rng(4);D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['sitekey']=E.source.astype(str)+'|'+E.site.astype(str)
def ci(q,B=80):
    # counts per site, then resample sites: fast
    s=q.sitekey.astype('category').cat.codes.values;n=s.max()+1;T={}
    for k in range(6,13):
        m=(q.k_t33==k).values;ix=index(k,True);T[k]=np.zeros((n,len(ix)));np.add.at(T[k],(s[m],[ix[c] for c in q.cub_t33[m]]),1)
    o=[]
    for _ in range(B): w=np.bincount(rng.integers(0,n,n),minlength=n);o.append(fw({k:w@T[k] for k in T}))
    return np.percentile(o,[2.5,97.5])
out={}
for lab,col in (('motif','mclass'),('family','family'),('continent','continent')):
    for g,e in E.groupby(col):
        if len(e)<200: continue
        O=tab(e);w=fw(O);lo,hi=ci(e);R={k:O[k]*(1-ONE[k]) for k in range(8,13)};out[f'{lab}: {g}']=dict(n=len(e),w=float(w),lo=float(lo),hi=float(hi),law=explained(O,LAW),with_w=explained(O,mix(w)));r=out[f'{lab}: {g}'];print(f"{lab}: {g:24s} n {r['n']:6d} w {w:.3f} [{lo:.3f} {hi:.3f}] law {r['law']:.3f} with w {r['with_w']:.3f}",flush=True)
w=fw(tab(E));lo,hi=ci(E,200);out['all']=dict(n=len(E),w=float(w),lo=float(lo),hi=float(hi));print('all',out['all']);json.dump(out,open('work/motifs.json','w'),indent=1)
