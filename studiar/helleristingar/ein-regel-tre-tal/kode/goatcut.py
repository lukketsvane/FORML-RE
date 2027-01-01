"""Goat or other four-legged animal in the Syunik and Kyzyl-Kel books: two cuts in height over width, and how many names they miss."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from base import *
D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup].copy();U['r']=U.h/U.w;U['src']=U.source.astype(str)
for s in ('armenia-syunik','altai-kyzyl-kel','armenia-geghama-1971','geghama-martirosyan','kalbak-tash-kubarev','manp-indus'):
    q=U[(U.src==s)&U.catalogue.isin(['caprid','quadruped_other'])];g=(q.catalogue=='caprid').to_numpy();r=q.r.to_numpy();best=(9,)
    if g.sum()<20 or (~g).sum()<20: print(s,'too few',g.sum(),(~g).sum());continue
    A=np.arange(.4,1.0,.02);B=np.arange(.9,1.8,.02)
    for a in A:
        for b in B:
            if b<=a: continue
            m=(r>a)&(r<b);e=np.mean(m!=g);best=min(best,(e,a,b))
    print(s,'goats',g.sum(),'others',(~g).sum(),'called goat if between %.2f and %.2f times as high as wide: %.1f of 100 names missed; always the commoner name misses %.0f'%(best[1],best[2],100*best[0],100*min(g.mean(),1-g.mean())))
    q=q.assign(b=pd.cut(q.r,[0,.5,.6,.7,.8,.9,1,1.1,1.2,1.3,1.4,5]));print('   ',pd.crosstab(q.catalogue,q.b).to_string().replace('\n','\n    '))
