"""The reading of every tracing, by the id it has in the Petroglyf database: kept or not, half, number of limbs, form, and whether a joint is in doubt."""
import sys;sys.path.insert(0,'work')
from base import *
D=pd.read_parquet('work/D.parquet');o=pd.DataFrame(dict(id=D.id,kept=(usable(D)&~D.dup).astype(int),half=D.half,limbs=D.k_t33,form=D.cub_t33.fillna(''),clear_1_0=(D['c1.0']==D.cub_t33).astype(int),clear_1_5=(D['c1.5']==D.cub_t33).astype(int)))
o.to_csv(sys.argv[1],index=False,compression=dict(method='gzip',mtime=0));print(len(o),int(o.kept.sum()),int((o.kept.eq(1)&o.limbs.between(6,12)).sum()),int((o.kept.eq(1)&o.limbs.between(6,12)&o.clear_1_5.eq(1)).sum()))
