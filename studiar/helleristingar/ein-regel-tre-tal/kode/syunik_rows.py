import sys,io,contextlib,json,re;sys.path.insert(0,'work')
with contextlib.redirect_stdout(io.StringIO()):
    from base import *
D=pd.read_parquet('work/D.parquet');U=D[usable(D)];E=U[~U.dup].copy();E=E[E.k_t33.between(6,12)];C=E[E['c1.0']==E.cub_t33].copy()
one={k:forms(k,True)[int(np.argmin(feats(k,True)[:,2]))] for k in range(6,13)};E['line']=[one[k]==c for k,c in zip(E.k_t33,E.cub_t33)];C['line']=[one[k]==c for k,c in zip(C.k_t33,C.cub_t33)]
g=C[(C.mclass=='caprid')];s=g[g.source=='armenia-syunik'];print('Syunik by limbs',{k:(int(v.line.sum()),len(v)) for k,v in s.groupby('k_t33')});a=g[g.source.isin(['altai-kyzyl-kel','kalbak-tash-kubarev'])];print('Altai',{k:(int(v.line.sum()),len(v)) for k,v in a.groupby('k_t33')})
v=C[C.source.isin(['armenia-syunik'])&~C.mclass.isin(['caprid','quadruped_other'])];print('Syunik others',{k:(int(x.line.sum()),len(x)) for k,x in v.groupby('mclass')})
o=pd.read_parquet('work/o_organisms_open.parquet');print(o.columns.tolist(),len(o));print(o.head(3).to_string())
